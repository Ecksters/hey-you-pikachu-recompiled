// Standalone C++17 test. No ROM, model, emulator or audio device required.
#include "../src/vru/speech_endpoint.h"
#include <cstdio>
#include <cstdlib>

using Detector = hyp::vru::SpeechEndpoint;
using Event = Detector::Event;

static void expect(bool condition, const char* test) {
    if (!condition) {
        std::fprintf(stderr, "FAIL: %s\n", test);
        std::exit(1);
    }
}

int main() {
    Detector d;
    auto feed = [&](int ms, float rms, Event expected = Event::None) {
        for (int i = 0; i < ms; i += Detector::frame_ms) {
            auto event = d.step(rms);
            expect(event == (i + Detector::frame_ms == ms ? expected : Event::None),
                   "unexpected event or event timing");
        }
    };
    auto speak = [&] {
        feed(40, .1f, Event::Onset);
        feed(300, .1f);
    };
    for (int gap : {0, 200, 400, 420, 450, 480, 510, 540, 600, 800}) {
        d.reset();
        feed(12000, .001f);
        expect(!d.busy && !d.cancelled, "idle stays ready to listen");
        speak();
        if (gap <= 420) {
            feed(gap, .001f);
            expect(d.busy, "short gap should not split the word");
            feed(220, .08f);
        }
        feed(440, .001f, Event::Complete);
    }
    d.reset();
    feed(20, .1f);
    feed(500, 0);
    expect(!d.busy, "isolated click");
    feed(40, .1f, Event::Onset);
    feed(440, 0, Event::Cancel);
    expect(d.cancelled && !d.busy, "short false start");
    speak();
    expect(d.busy && !d.cancelled, "fresh onset after cancellation");
    feed(440, 0, Event::Complete);

    d.reset();
    speak();
    feed(4660, .1f, Event::Cancel);
    feed(3000, .1f);
    expect(!d.busy && d.cancelled, "do not re-trigger on the same long sound");
    feed(440, 0);
    speak();
    feed(440, 0, Event::Complete);

    d.reset();
    feed(1000, .00005f);
    feed(40, .0005f, Event::Onset);
    feed(300, .0005f);
    feed(440, .00005f, Event::Complete);
    d.reset();
    speak();
    feed(50, 0);
    expect(!d.release_ready(), "wait for the final microphone buffer");
    feed(10, 0);
    expect(d.busy && d.release_ready(), "explicit release can finish at 60 ms of quiet");
    expect(d.release_ready(true), "ordinary speech with pre-roll also finishes at 60 ms");
    feed(50, .1f);
    expect(!d.release_ready(), "a suffix while held resumes speech");
    feed(440, 0, Event::Complete);
    d.reset();
    feed(40, .014f, Event::Onset);
    feed(300, .014f);
    feed(90, 0);
    expect(!d.release_ready(), "retain the last quiet syllable");
    feed(10, 0);
    expect(d.release_ready(), "quiet commands finish with 100 ms of context");
    expect(!d.release_ready(true), "keep faint endings when pre-roll shifts decoder chunks");
    feed(50, 0);
    expect(!d.release_ready(true), "retain 160 ms with pre-roll");
    feed(10, 0);
    expect(d.release_ready(true), "faint speech with pre-roll can now finish");
    feed(280, 0, Event::Complete);

    // A short bump must not become a command just because Talk was released.
    d.reset();
    feed(40, .1f, Event::Onset);
    feed(100, 0);
    expect(!d.release_ready(), "reject a short tap on release");
    feed(340, 0, Event::Cancel);
    expect(!d.release_ready(), "a cancelled onset cannot finish a later press");
    std::puts("Speech endpoint tests passed");
}
