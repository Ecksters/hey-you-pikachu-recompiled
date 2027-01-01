# Offline voice recognition

Both builds use the pretrained [3M Zipformer keyword model](https://github.com/k2-fsa/sherpa-onnx/releases/tag/kws-models) from 2025-12-20. The encoder and joiner are quantized. The three ONNX files total 5.45 MB, or 8.79 MB including pronunciation data and tokens. Native libraries are additional. The previous base.en weights alone were 148 MB.

## How a command reaches the game

1. The game registers US sound records in a particular order. The host keeps their slot numbers, including duplicate pronunciations. Each listening session carries its own ID and dictionary generation.
2. The microphone processes 16 kHz mono samples in 10 ms blocks. After 40 ms above an adaptive threshold the emulated VRU reports BUSY. Brief clicks can cancel. Quiet gaps within speech keep the session open. After 440 ms of quiet an utterance can finish even while Talk stays down. Releasing Talk during speech allows up to 900 ms for the tail. A sustained five-second utterance cancels.
3. The recognizer searches the active slots directly. `us_phones.cpp` checks the record framing and checksum and approximates the US sound families. `vru_kws.cpp` adds pronunciations from the matching label, using the English dictionary and local overrides. Identical phone sequences favor the first registered raw pattern. An alias can only refer to an active slot. No ROM word dump is needed.
4. A single CPU inference thread uses a new stream per utterance. Trailing blanks give a suffix like “bolt” time to arrive. Coverage measures the share of voiced frames spanned by a detection. It is not a probability. Quiet or higher-pitched misses can trigger extra attempts with gain, resampling or rumble filtering.
5. The host discards results from expired jobs, replaced dictionaries and previous listens. Recognition has a three-second deadline for releasing Talk. This expires the result without interrupting a native inference call. The game controls the bubble through its regular voice calls. There are no HUD writes or game code patches.

The endpoint is an approximation based on a US VRU, its original mic, a Raphnet adapter and headset playback. In a pause sweep, 420 ms inside a word stayed together and 450 ms split it. In-game testing also showed the real unit could send while Z was held. The chosen thresholds are host heuristics. Neither signal levels nor result distances are calibrated hardware measurements.

## Building and checking

CMake runs `tools/prepare_voice.py` to verify and extract the pinned [sherpa-onnx releases](https://github.com/k2-fsa/sherpa-onnx/releases) and model. It caches downloads under `build/voice-cache`. Windows uses v2.0.4. Android uses v1.12.31 because the newer runtime crashed at load time on two ARM64 translation images. Each uses its matching C header. The APK installs the assets locally on first use and after updates. The word picker works without microphone permission.

From a configured Windows Release tree, in a developer shell with Ninja and CMake on PATH, run

```powershell
cmake --build build/win-Release --target test_records test_speech_endpoint asr_test
ctest --test-dir build/win-Release -R 'vru_records|speech_endpoint' --output-on-failure
cd build/win-Release
.\asr_test.exe data/models/zipformer 01-thunder.wav thundershock thunderbolt thunder
.\asr_test.exe data/models/zipformer 02-thunderbolt.wav thundershock thunderbolt thunder
```

Use the two WAVs from [issue #4](https://github.com/RexTheLost/hey-you-pikachu-recompiled/issues/4) or your own 16-bit PCM clips. The CLI uses phrase labels and should return slots 2 and 1 in that three-word list.

For the full dictionary check, start with a progressed US save at the main menu. Set `HYP_CONTROL` to an empty command file before launching. Append `speak <absolute path to the first WAV>`, wait for the attack to finish and append a separate command for the second WAV. Check `data/voice.log` for set 0 with 59 entries and slots 45 then 44. This injects complete utterances. To check live timing, hold Talk silently, say a command and stay quiet without releasing. Check for a single delivery and a fresh listen after the game rearms. Also try a short pause between syllables and a scene change during recognition.

## Development replay

Only the final saved take per speaker and prompt counted. Each clip was tested against its assigned game word list. A correct result means the requested command after grouping numbered variants. A wrong command and no match both count as misses.

| Speaker | Final takes | Whisper base.en | Parakeet Redux prototype | Zipformer |
|---|---:|---:|---:|---:|
| Adult male | 458 | 423 | 422 | 455 |
| Child aged 6 | 33 | 30 | 27 | 32 |
| Child aged 8 | 53 | 50 | 44 | 52 |
| Total | 544 | 503 (92.5%) | 493 (90.6%) | 539 (99.1%) |

The baselines used full-file replay. Zipformer also matched 539 in a Windows replay through the microphone worker with 512-sample blocks and trailing silence. Two similar calls resolved to `pi-ka` and three prompts produced no command. The same speakers helped tune pronunciations and retries. The model weights were unchanged. The adult supplied most clips, and the children recorded different-sized subsets. These results measure regressions on known voices. They cannot establish accuracy on new players, background false positives or superiority over the original hardware. The private recordings are excluded.
