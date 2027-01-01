// Build against the selected project's unmodified asr.cpp and matching header.
// Default: upstream Whisper. Define REPLAY_REDUX for the experimental adapter.
#include "hyp_asr.h"
#include <algorithm>
#include <cctype>
#include <cstdarg>
#include <cstdio>
#include <iostream>
#include <sstream>

#ifdef REPLAY_REDUX
namespace hyp::vru {
void voice_log(const char* fmt, ...) {
    va_list args;
    va_start(args, fmt);
    std::vfprintf(stderr, fmt, args);
    va_end(args);
}
}
#endif

int main(int argc, char** argv) {
    if (argc != 2 || !hyp::asr::load_model(argv[1])) return 1;
    std::vector<std::vector<std::string>> dictionaries;
    std::string line, word;
    while (std::getline(std::cin, line) && !line.empty()) {
        std::istringstream fields(line);
        auto& words = dictionaries.emplace_back();
        while (std::getline(fields, word, '\t')) words.push_back(word);
    }
    while (std::getline(std::cin, line)) {
        const auto sep = line.find('\t');
        if (sep == line.npos) return 2;
        const auto sid = std::stoul(line.substr(0, sep));
        std::vector<float> pcm;
        if (!hyp::asr::read_wav(std::filesystem::u8path(line.substr(sep + 1)), pcm) || pcm.empty()) return 3;
        const auto result = hyp::asr::recognize(pcm, dictionaries.at(sid));
        if (result.seconds <= 0) return 4;
        // Match the desktop worker's post-decode checks with had_voice=true.
        bool reject = std::none_of(result.text.begin(), result.text.end(),
            [](unsigned char c) { return std::isalnum(c); });
#ifndef REPLAY_REDUX
        reject = reject || result.no_speech > 0.8f;
#endif
        std::cout << (reject ? -1 : result.index) << '\n';
    }
}
