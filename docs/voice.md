# Offline voice recognition

[Protocol and hardware research](vru/README.md) · [Detailed replay results](testing.md) · [Android device checks](android.md#device-checks)

Both builds use the pretrained [3M Zipformer keyword model](https://github.com/k2-fsa/sherpa-onnx/releases/tag/kws-models) from 2025-12-20. The encoder and joiner are quantized. The three ONNX files total 5.45 MB, or 8.79 MB including pronunciation data and tokens. Native libraries are additional. The previous base.en weights alone were 148 MB.

## How a command reaches the game

1. The game registers US sound records in a particular order. The host keeps their slot numbers, including duplicate pronunciations. Each listening session carries its own ID and dictionary generation.
2. The microphone processes 16 kHz mono samples in 10 ms blocks. After 40 ms above an adaptive threshold the emulated VRU reports BUSY. Brief clicks can cancel. Quiet gaps within speech keep the session open. After 440 ms of quiet an utterance can finish even while Talk stays down. Releasing Talk lets capture finish sooner. A sustained five-second utterance cancels.
3. The recognizer searches the active slots directly. `us_phones.cpp` checks the record framing and checksum and approximates the US sound families. `vru_kws.cpp` adds pronunciations from the matching label, using the English dictionary and local overrides. Identical phone sequences favor the first registered raw pattern. An alias can only refer to an active slot. No ROM word dump is needed.
4. Each attempt uses a fresh keyword stream. Trailing blanks give a suffix like “bolt” time to arrive. Coverage measures the share of voiced frames spanned by a detection. Quiet or higher-pitched misses can trigger extra attempts with gain, resampling or rumble filtering.
5. The host discards results from expired jobs, replaced dictionaries and previous listens. Recognition has a three-second deadline for releasing Talk. This expires the result without interrupting a native inference call. The game controls the bubble through its regular voice calls. There are no HUD writes or game code patches.

The endpoint is an approximation based on a US VRU, its original mic, a Raphnet adapter and headset playback. In a pause sweep, 420 ms inside a word stayed together and 450 ms split it. In-game testing also showed the real unit could send while Z was held. The chosen thresholds are host heuristics. Neither signal levels nor result distances are calibrated hardware measurements.

## Pronunciation and timing

The ordinary match takes priority. After a miss, a filtered pitch estimate of at least 240 Hz makes additional pronunciations eligible. The recognizer estimates pitch afresh for each utterance. It never needs an age setting or a speaker profile. The alternatives come from the active phone sequences. For example, R or L can become W and TH can become S. An alternative cannot override an existing pronunciation or map to competing slots. To handle drawn-out syllables, the last retries can shorten voiced audio with waveform-similarity overlap-add before lowering pitch.

The first pass runs alone. Independent retries use up to four CPU threads including the caller, capped at half the reported logical CPUs with a minimum of one. Each ONNX inference uses one thread. A strong result can cancel work at lower priority. The same ordered decision rules apply regardless of which thread finishes first.

## Streaming during Talk

The microphone worker feeds the current keyword stream about every 160 ms during speech. It saves any early hits and scores them only when the utterance is complete. It can resume that stream only for the same audio prefix, model and keywords. A new press, a change in gain or a different dictionary starts a fresh stream. The usual confirmation and retry rules still apply.

Windows keeps up to 300 ms of audio from before the press to protect the first syllable. If the first pass misses and that lead-in was quiet, the worker tries again without it. Both passes use the same trailing silence. Android skips pre-roll to limit speaker bleed.

Keep holding Talk through the last syllable. On release, both platforms count quiet time already captured and fill the remaining decoder context with zeros in memory. Ordinary speech needs 60 ms of quiet. Faint speech (peak block RMS below 0.035) needs 100 ms, or 160 ms with Windows pre-roll. The longer window preserved a faint “Thunderbolt” in replay. The recorder sets a deadline of 120 ms after release, extended to 180 ms for faint speech with pre-roll. These limits cover capture only. Recognition retries can take longer.

## Android Talk release

### Galaxy Tab S5e measurements

An Android 11 SM-T720 replayed nine adult final takes in ten tests. Thunderbolt ran in two dictionaries. The harness used the game's word labels and voice records, fed 16 kHz mono audio in 10 ms blocks, released Talk at the start of the final pause and supplied silence afterward. We timed release to the microphone worker's VRU submission. This excludes physical mic latency, rendering and the game's response. Each case ran once per build. Both versions chose the same slot in every pair.

| Replay | Previous | Streaming |
|---|---:|---:|
| Median of ten | 450 ms | 260 ms |
| Thunder | 449 ms | 236 ms |
| Thunderbolt, general talk | 448 ms | 197 ms |
| Pikachu | 455 ms | 299 ms |
| Pull | 663 ms | 527 ms |

Retries can still take longer. These measurements are specific to this tablet and sample. The overlay checks for fresh results every 32 ms around a touch press.

A separate Windows replay compared the full quiet tail with the Android release rule using the same 683 final takes and 683 out-of-list controls as the [six-speaker tests](testing.md). The simulator kept the first 60 or 100 ms of the final pause, replacing the rest with silence. Both versions matched 669 of 683 intended words and accepted 8 of 683 out-of-list commands. All decisions agreed. Whole-file decoding scored 671 of 683. Neither replay includes speaker bleed, microphone startup or a player releasing mid-word.

## Building and checking

CMake runs `tools/prepare_voice.py` to verify and extract the pinned [sherpa-onnx releases](https://github.com/k2-fsa/sherpa-onnx/releases) and model. It caches downloads under `build/voice-cache`. Windows uses v2.0.4. Android uses v1.12.31 because the newer runtime crashed at load time on two ARM64 translation images. Each uses its matching C header. The APK installs the assets locally on first use and after updates. The word picker works without microphone permission.

From a configured Windows Release tree, in a developer shell with Ninja and CMake on PATH, run

```powershell
cmake --build build/win-Release --target test_records test_speech_endpoint test_adaptation asr_test
ctest --test-dir build/win-Release -R 'vru_records|speech_endpoint|speech_adaptation' --output-on-failure
cd build/win-Release
.\asr_test.exe data/models/zipformer 01-thunder.wav thundershock thunderbolt thunder
.\asr_test.exe data/models/zipformer 02-thunderbolt.wav --verify-stream thundershock thunderbolt thunder
```

Use the two WAVs from [issue #4](https://github.com/RexTheLost/hey-you-pikachu-recompiled/issues/4) or your own 16-bit PCM clips. The CLI uses phrase labels and should return slots 2 and 1 in that three-word list. The optional `--verify-stream` check fails if incremental decoding changes the slot or coverage for the same PCM.

For the full dictionary check, start with a progressed US save at the main menu. Set `HYP_CONTROL` to an empty command file before launching. Append `speak <absolute path to the first WAV>`, wait for the attack to finish and append a separate command for the second WAV. Check `data/voice.log` for set 0 with 59 entries and slots 45 then 44. This injects complete utterances. To check live timing, hold Talk silently, say a command and stay quiet without releasing. Check for a single delivery and a fresh listen after the game rearms. Also try a short pause between syllables and a scene change during recognition.

## Six-speaker replay

Each system received the last saved WAV per speaker and prompt with the assigned active dictionary. A correct result means the intended command after grouping numbered variants. Wrong commands and rejections both count as misses. The recordings remain private.

| Speaker | Final takes | Whisper base.en | Parakeet Redux | Original Zipformer | Adaptive Zipformer |
|---|---:|---:|---:|---:|---:|
| Adult male | 458 | 423 | 422 | 455 | 455 |
| Child aged 6 | 33 | 30 | 27 | 32 | 32 |
| Child aged 8 | 53 | 50 | 44 | 52 | 52 |
| Child aged 4 | 33 | 25 | 20 | 13 | 31 |
| Child aged 10 | 53 | 49 | 50 | 49 | 50 |
| Adult female | 53 | 52 | 51 | 50 | 51 |
| **Total** | **683** | **629 (92.1%)** | **614 (89.9%)** | **651 (95.3%)** | **671 (98.2%)** |

We froze the original Zipformer profile after the first three speakers. On the next three, Whisper scored 126/139, Redux 121/139 and the frozen profile 112/139. We then used those voices to improve the adaptive retries. All six speakers now count as development data. The adult male contributed most of the prompts. The three later sessions included extra audio before and after the button press. A fresh speaker group would be needed to estimate generalization.

The adaptive recognizer recovered 20 rejections and retained all previously correct commands. The four-year-old gained 18, including Thunder, Thunderbolt and Thundershock. Two similar calls still resolve to the wrong command and ten prompts return no command. The unchanged pretrained weights and model files require no new downloads.

The expanded checks reuse the same audio across the 43 game lists. The recognizer selected the intended command in 3,316 of 3,484 additional eligible contexts. When the target was absent, 8 of 683 primary controls and 4 of 225 additional controls still produced a command. Those 12 false activations were present before adaptation as well. These controls do not measure responses to arbitrary conversation or room noise.

## Windows timing

### Release to VRU submission

We replayed all six speakers’ final takes through the Windows microphone worker in RC2 and the streaming build. The harness replaced the input device and VRU receiver, supplied 300 ms of silent pre-roll, and released Talk at the start of the final pause. The accelerated replay preserved the recorded tail and filled missing samples with zeros.

**All 1,366 decisions agreed**, including duplicate slots, rejections and cases with no submission. Both builds matched 670/683 intended commands (98.1%) and accepted 10/683 out-of-list controls. The four-year-old scored 30/33. The separate [whole-file benchmark](testing.md) bypasses capture and endpoint detection.

For timing, we repeated 11 commands at real-time cadence in 10 ms blocks on a Core i5-14600K. Ten came from the adult male session. We also included the four-year-old’s faint “Thunderbolt” to exercise retries. Each clip ran once per build. These times include capture after release and recognition, excluding physical microphone latency, the next game poll and rendering.

| Release to submission | RC2 | Streaming |
|---|---:|---:|
| Median of 11 | 451 ms | 89 ms |
| Thunder, adult | 452 ms | 82 ms |
| Thunderbolt, adult | 451 ms | 81 ms |
| Thunderbolt, age 4 | 837 ms | 534 ms |

### Earlier decoder experiments

The four-year-old’s 33 prompts exercise many retries. On a Core i5-14600K, two warm runs per build gave a median of 349 ms for serial adaptive recognition and 170 ms with concurrent retries. Mean total CPU time increased from 300 to 389 ms per recording. This measures full-file processing on the development build, excluding capture and gameplay.

In a separate timing test on the development build, a Windows microphone harness replaced the microphone source and VRU receiver. We released Talk at the start of the last pause and fed the final 44 blocks at 10 ms intervals. Timing starts at the last required capture block and ends at result submission. **The 440 ms pause, device buffering and next game poll are outside this measurement.** The table compares the same adaptive decoder before and after provisional decoding.

| Additional wait | Under 16.67 ms | Median | 90th percentile |
|---|---:|---:|---:|
| Previous, two runs | 0/66 | 205.06 ms | 277.2 ms |
| Provisional, two runs | 46/66 | 0.15 ms | 201.3 ms |
| Previous, low-level noise | 0/33 | 171.76 ms | 214.8 ms |
| Provisional, low-level noise | 18/33 | 0.20 ms | 244.4 ms |

Where the recording ended early, we filled missing quiet time with zeros, then repeated the test with Gaussian noise at 0.0005 RMS. Repeated runs used the same 33 recordings. These development timings illustrate the trade-off. A discarded prediction can make the slowest responses slower, especially with noise.

We also reran the microphone harness on the integrated Windows voice code with game labels and the full English lexicon. It finished within 16.67 ms of the last required block on 23/33 clips with zero padding and 19/33 with noise in the missing tail. The corresponding medians were 0.15 and 0.21 ms. The slowest responses took 228 and 238 ms. These are single runs, separate from the development measurements above.

The paired microphone tests selected identical slots with and without provisional decoding. With zero padding both scored 29/33, compared with 31/33 on whole WAVs. The microphone path also missed Thunder and Pika-pika-pi for this speaker. The full-file score measures the decoder separately from capture and endpoint behavior.
