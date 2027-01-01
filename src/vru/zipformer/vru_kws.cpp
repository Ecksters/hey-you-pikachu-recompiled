#include "vru_kws.h"
#include <algorithm>
#include <cctype>
#include <charconv>
#include <cmath>
#include <fstream>
#include <sherpa-onnx/c-api/c-api.h>
#include <sstream>
#include <stdexcept>
#include <string_view>
#include <unordered_map>
#include <unordered_set>

namespace vru_kws {
namespace {
using namespace std;
using Phones = unordered_map<string, vector<string>>;
string label(string s) {
    while (!s.empty() &&
           (isdigit((unsigned char)s.back()) || s.back() == '!' || s.back() == '?' || s.back() == '-'))
        s.pop_back();
    for (char &c : s)
        c = c == ' ' ? '-' : (char)toupper((unsigned char)c);
    return s;
}

void read_phones(Phones &table, const filesystem::path &file, bool append) {
    ifstream in(file);
    if (!in)
        throw runtime_error("Missing pronunciation file");
    string line;
    while (getline(in, line)) {
        if (line.empty() || line[0] == '#')
            continue;
        auto i = line.find(' ');
        if (i == string::npos)
            throw runtime_error("Invalid pronunciation line");
        auto &choices = table[line.substr(0, i)];
        if (!append)
            choices.clear();
        choices.push_back(line.substr(i + 1));
    }
}

vector<string> pronunciations(const Phones &table, const string &word) {
    auto it = table.find(word);
    if (it != table.end())
        return it->second;
    istringstream parts(word);
    vector<string> variants{""};
    string part;
    while (getline(parts, part, '-')) {
        auto p = table.find(part);
        if (p == table.end())
            return {};
        vector<string> next;
        for (const auto &prefix : variants)
            for (const auto &phones : p->second)
                next.push_back(prefix.empty() ? phones : prefix + " " + phones);
        variants.swap(next);
    }
    return variants;
}

// Estimate the fundamental from voiced 40 ms frames. Reject weak or
// inconsistent periodicity instead of classifying noise as a high voice.
float pitch(span<const float> samples, float floor) {
    vector<int> periods;
    for (size_t pos = 0; pos + 640 <= samples.size(); pos += 320) {
        float x[640], mean = 0, energy = 0;
        for (float v : samples.subspan(pos, 640))
            mean += v;
        for (size_t i = 0; i < 640; ++i) {
            x[i] = samples[pos + i] - mean / 640;
            energy += x[i] * x[i];
        }
        if (energy < 640 * floor * floor)
            continue;
        float peak = .45f * energy;
        int period = 0;
        for (int lag = 36; lag <= 200; ++lag) {
            float sum = 0;
            for (int i = lag; i < 640; ++i)
                sum += x[i] * x[i - lag];
            if (sum > peak) {
                peak = sum;
                period = lag;
            }
        }
        if (period)
            periods.push_back(period);
    }
    if (periods.size() < 3)
        return 0;
    auto mid = periods.begin() + periods.size() / 2;
    nth_element(periods.begin(), mid, periods.end());
    return 16000.f / *mid;
}

vector<float> resample(span<const float> samples, double rate) {
    vector<float> out;
    out.reserve(size_t(samples.size() / rate) + 1);
    for (size_t n = 0; n * rate < samples.size(); ++n) {
        double pos = n * rate;
        size_t i = size_t(pos);
        double next = samples[min(i + 1, samples.size() - 1)];
        out.push_back(float(samples[i] + (next - samples[i]) * (pos - i)));
    }
    return out;
}

vector<float> frame_levels(span<const float> input) {
    vector<float> levels;
    levels.reserve(input.size() / 160);
    for (size_t i = 0; i + 160 <= input.size(); i += 160) {
        float sum = 0;
        for (float x : input.subspan(i, 160))
            sum += x * x;
        levels.push_back(sqrtf(sum / 160));
    }
    return levels;
}

// Two one-pole high-pass stages at 200 Hz, only used on quieter
// high voices. Reset both stages at every push-to-talk boundary.
vector<float> remove_rumble(span<const float> pcm) {
    constexpr double pole = .9244652503762558; // exp(-2*pi*200/16000)
    vector<float> filtered(pcm.begin(), pcm.end());
    for (int pass = 0; pass < 2; ++pass) {
        double prev = 0, y = 0;
        for (float &v : filtered) {
            y = pole * y + v - prev;
            prev = v;
            v = float(y);
        }
    }
    for (float &v : filtered)
        v = clamp(v * 4, -1.f, 1.f);
    return filtered;
}

} // namespace

struct Recognizer::Impl {
    Phones phones, fallback, filtered;
    unique_ptr<const SherpaOnnxKeywordSpotter, decltype(&SherpaOnnxDestroyKeywordSpotter)> model{
        nullptr, SherpaOnnxDestroyKeywordSpotter};
};

Recognizer::Recognizer(const filesystem::path &data) : impl(make_unique<Impl>()) {
    if (filesystem::exists(data / "english.phone"))
        read_phones(impl->phones, data / "english.phone", false);
    if (filesystem::exists(data / "custom.phone"))
        read_phones(impl->phones, data / "custom.phone", false);
    if (filesystem::exists(data / "variants.phone"))
        read_phones(impl->phones, data / "variants.phone", true);
    if (filesystem::exists(data / "fallback.phone"))
        read_phones(impl->fallback, data / "fallback.phone", true);
    impl->filtered = impl->fallback;
    if (filesystem::exists(data / "filtered.phone"))
        read_phones(impl->filtered, data / "filtered.phone", true);
    auto path = [&](const char *name) {
        auto file = data / name;
        if (!filesystem::is_regular_file(file))
            throw runtime_error(string("Missing ") + name);
        auto utf = file.u8string();
        return string(utf.begin(), utf.end());
    };
    auto encoder = path("encoder.onnx"), decoder = path("decoder.onnx"), joiner = path("joiner.onnx");
    auto tokens = path("tokens.txt"), empty = path("empty.txt");
    if (filesystem::file_size(data / "empty.txt"))
        throw runtime_error("Base keyword file must be empty");
    SherpaOnnxKeywordSpotterConfig config{};
    config.feat_config.sample_rate = 16000;
    config.feat_config.feature_dim = 80;
    config.model_config.transducer.encoder = encoder.c_str();
    config.model_config.transducer.decoder = decoder.c_str();
    config.model_config.transducer.joiner = joiner.c_str();
    config.model_config.tokens = tokens.c_str();
    config.model_config.num_threads = 1;
    config.model_config.provider = "cpu";
    config.keywords_file = empty.c_str();
    config.max_active_paths = 8;
    config.keywords_score = 1.f;
    config.keywords_threshold = .25f;
    config.num_trailing_blanks = 15; // keep "Thunder" open for a possible suffix
    impl->model.reset(SherpaOnnxCreateKeywordSpotter(&config));
    if (!impl->model)
        throw runtime_error("Cannot load Zipformer");
}
Recognizer::~Recognizer() = default;

string Recognizer::keywords(span<const Entry> entries) const { return build_keywords(entries, Pass::Normal); }

string Recognizer::build_keywords(span<const Entry> entries, Pass pass) const {
    const bool retry = pass != Pass::Normal;
    const bool clean = pass == Pass::Filtered;
    string result;
    unordered_set<string> seen;
    auto add = [&](const string &phones, size_t i) {
        if (!phones.empty() && seen.insert(phones).second) {
            result += phones;
            if (retry) {
                if (phones.find(':') == string::npos)
                    result += clean ? " :0.9" : " :1.8";
                if (phones.find('#') == string::npos)
                    result += clean ? " #0.18" : " #0.12";
            }
            result += " @" + to_string(i) + "\n";
        }
    };
    // Prefer an exact sound-unit slot if the same phones occur in the lexicon.
    for (size_t i = 0; i < entries.size(); ++i) {
        add(us_phones(entries[i].pattern), i);
    }
    for (size_t i = 0; i < entries.size(); ++i) {
        auto name = entries[i].name;
        if (!name.empty())
            for (const auto &p : pronunciations(impl->phones, label(name)))
                add(p, i);
        if (retry && !name.empty())
            for (const auto &p : pronunciations(clean ? impl->filtered : impl->fallback, label(name)))
                add(p, i);
    }
    return result;
}

Match Recognizer::recognize(span<const float> pcm, span<const Entry> entries) const {
    if (pcm.empty() || entries.empty())
        return {};
    auto levels = frame_levels(pcm);
    if (levels.empty())
        return {};
    const float peak = *max_element(levels.begin(), levels.end());
    if (peak < .00015f)
        return {};
    // Leave normal levels alone. Use a fixed gain for the whole utterance
    // so quiet gaps stay quiet. Skip steady signals and near-silence.
    vector<float> boosted;
    if (peak < .0125f) {
        const size_t quiet = count_if(levels.begin(), levels.end(), [&](float x) { return x < peak * .25f; });
        if (quiet * 5 < levels.size())
            return {};
        float gain = 1;
        while (gain < 128 && peak * gain < .035f)
            gain *= 2;
        boosted.assign(pcm.begin(), pcm.end());
        for (float &sample : boosted)
            sample = clamp(sample * gain, -1.f, 1.f);
        pcm = boosted;
        for (float &level : levels)
            level *= gain;
    }
    float floor;
    vector<float> speech;
    auto locate = [&] {
        floor = max(.001f, *max_element(levels.begin(), levels.end()) * .04f);
        speech.clear();
        for (size_t i = 0; i < levels.size(); ++i)
            if (levels[i] > floor)
                speech.push_back(i * .01f);
    };
    locate();
    if (speech.size() < 5)
        return {};
    string kw = keywords(entries);
    if (kw.empty())
        return {};
    const auto *m = impl->model.get();
    static constexpr float padding[19200] = {};
    struct Hit {
        Match match;
        int phones = 0;
        size_t uncovered = 0;

        // Allow 200 ms outside a short keyword, but require at least
        // 65% of speech and avoid single-vowel guesses.
        bool strong() const {
            return match.coverage >= .80f || (phones >= 3 && match.coverage >= .65f && uncovered <= 20);
        }
    };
    auto decode = [&](int lead, span<const float> input, float rate) {
        Hit hit;
        const float offset = float(lead) / 16000;
        unique_ptr<const SherpaOnnxOnlineStream, decltype(&SherpaOnnxDestroyOnlineStream)> stream(
            SherpaOnnxCreateKeywordStreamWithKeywords(m, kw.c_str()), SherpaOnnxDestroyOnlineStream);
        auto *s = stream.get();
        if (!s)
            return hit;
        if (lead)
            SherpaOnnxOnlineStreamAcceptWaveform(s, 16000, padding, lead);
        SherpaOnnxOnlineStreamAcceptWaveform(s, 16000, input.data(), int32_t(input.size()));
        // Finish lookahead entirely in memory, with no extra wall-clock wait on Z release.
        SherpaOnnxOnlineStreamAcceptWaveform(s, 16000, padding, 19200);
        SherpaOnnxOnlineStreamInputFinished(s);
        while (SherpaOnnxIsKeywordStreamReady(m, s)) {
            SherpaOnnxDecodeKeywordStream(m, s);
            unique_ptr<const SherpaOnnxKeywordResult, decltype(&SherpaOnnxDestroyKeywordResult)> r(
                SherpaOnnxGetKeywordResult(m, s), SherpaOnnxDestroyKeywordResult);
            if (!r || !r->keyword || r->count <= 0 || !r->timestamps)
                continue;
            string_view key(r->keyword);
            size_t i = 0;
            auto parsed = from_chars(key.data(), key.data() + key.size(), i);
            if (parsed.ec != errc{} || parsed.ptr != key.data() + key.size() || i >= entries.size())
                continue;
            float first = r->timestamps[0] - (rate == 1.f ? .06f : .12f);
            // Timestamps mark onsets. A held final vowel can account for much
            // of a short word. English vowel tokens end in a stress digit.
            string_view lastPhone =
                r->tokens_arr && r->tokens_arr[r->count - 1] ? r->tokens_arr[r->count - 1] : "";
            bool held = r->count <= 4 && !lastPhone.empty() && isdigit((unsigned char)lastPhone.back());
            float last = r->timestamps[r->count - 1] + (rate == 1.f ? .12f : held ? .36f : .22f);
            auto covered = count_if(speech.begin(), speech.end(), [&](float t) {
                return t + offset >= first * rate && t + offset <= last * rate;
            });
            float coverage = float(covered) / speech.size();
            if (coverage > hit.match.coverage)
                hit = {{int(i), coverage, entries[i].name}, r->count, speech.size() - size_t(covered)};
        }
        return hit;
    };

    auto original = [&]() -> Match {
        Match best = decode(0, pcm, 1).match;
        if (best.coverage >= .5f)
            return best;

        // Shift short vowels away from a streaming chunk boundary.
        if (speech.back() - speech.front() <= .75f) {
            auto shifted = decode(1280, pcm, 1).match;
            if (shifted.coverage >= .60f)
                return shifted;
            if (shifted.coverage > best.coverage)
                best = shifted;
        }

        // A pitch estimate is local to this utterance. Never change an accepted
        // slot, the active vocabulary, or the audio supplied by the caller.
        const int partial = best.index;
        const float hz = pitch(pcm, floor);
        if (hz < 220)
            return {-1, best.coverage, {}};
        kw = build_keywords(entries, Pass::Pitch);
        auto attempt = [&](double rate) { return decode(0, resample(pcm, rate), float(rate)); };

        // A weak hit needs the same slot in the original or the first
        // normalized pass. Very short words need support from the original.
        const Hit first = attempt(.90);
        const auto &candidate = first.match;
        if (first.strong() || (candidate.index == partial && candidate.coverage >= .5f))
            return candidate;
        const bool verify = candidate.coverage >= .5f && first.phones > 3;
        if (verify) {
            auto confirm = attempt(.95).match;
            if (confirm.index == candidate.index && confirm.coverage >= .5f)
                return candidate.coverage > confirm.coverage ? candidate : confirm;
        }
        // Try a larger shift, then near-natural speed for drawn-out speech.
        for (double rate : {hz > 300 ? .80 : .75, .98}) {
            auto hit = attempt(rate);
            const bool repeated = hit.match.index == partial || (verify && hit.match.index == candidate.index);
            if (hit.strong() || (repeated && hit.match.coverage >= .5f))
                return hit.match;
        }
        return {};
    };
    Match best = original();
    if (best.index >= 0 || *max_element(levels.begin(), levels.end()) > .06f)
        return best;

    // Rumble can mask pitch and make the entire recording appear voiced.
    // Recompute both on the cleaned waveform before retrying.
    auto filtered = remove_rumble(pcm);
    levels = frame_levels(filtered);
    locate();
    if (speech.size() < 8 || pitch(filtered, floor) < 220)
        return best;
    kw = build_keywords(entries, Pass::Filtered);
    // Provide a short noise-free lead for words right at the start.
    auto normal = decode(2560, filtered, 1);
    if (normal.match.coverage >= .80f)
        return normal.match;
    auto retry = speech.front() >= .40f ? decode(0, filtered, 1) : decode(2560, resample(filtered, .75), .75f);
    return retry.match.coverage >= .80f ? retry.match : best;
}
} // namespace vru_kws
