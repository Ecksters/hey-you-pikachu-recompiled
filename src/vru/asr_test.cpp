// asr_test <model-directory> <wav> [--verify-stream] "phrase" "phrase" ...
// Runs the VRU recognizer on a WAV file (any rate, 16-bit PCM, mono or stereo).
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

#include "hyp_asr.h"

int main(int argc, char** argv) {
    bool verify = argc > 3 && std::strcmp(argv[3], "--verify-stream") == 0;
    int first = verify ? 4 : 3;
    if (argc <= first) {
        std::fprintf(stderr, "usage: asr_test <model-directory> <file.wav> [--verify-stream] phrase...\n");
        return 2;
    }
    std::vector<vru_kws::Entry> phrases;
    for (int i = first; i < argc; i++) phrases.push_back({argv[i], {}});
    std::vector<float> pcm;
    if (!hyp::asr::read_wav(argv[2], pcm)) { std::fprintf(stderr, "can't read %s\n", argv[2]); return 1; }
    if (!hyp::asr::load_model(argv[1])) return 1;
    auto r = hyp::asr::recognize(pcm, phrases);
    if (verify) {
        vru_kws::Prefix prefix;
        constexpr size_t step = hyp::asr::sample_rate * 160 / 1000;
        for (size_t i = step; i < pcm.size(); i += step)
            hyp::asr::advance(prefix, std::span(pcm).first(i), phrases);
        auto streamed = hyp::asr::recognize(pcm, phrases, &prefix);
        if (r.index != streamed.index || r.score != streamed.score) {
            std::fprintf(stderr, "Streaming mismatch: slot %d vs %d, coverage %.6f vs %.6f\n",
                         r.index, streamed.index, r.score, streamed.score);
            return 1;
        }
        std::puts("Streaming slot and coverage match the full decode.");
    }
    std::printf("slot %d: %s (coverage %.2f, %.2fs)\n", r.index,
                r.index >= 0 ? r.text.c_str() : "(no match)", r.score, r.seconds);
    return 0;
}
