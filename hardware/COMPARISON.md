# Comparing real and emulated recognition

> Research archive. These are the tools and procedures used for the [English VRU measurements](../docs/vru/hardware.md). Examples assume the original standalone lab layout. Full replays depend on local catalogs, recordings, historical comparison binaries and the standalone `vru_check` worker. The game builds independently of this directory.

Use [the bench setup](README.md) first. The comparison scripts share the existing Voice Lab final-take rule. Only the lexicographically last timestamped WAV per speaker and prompt enters the experiment. Earlier pronunciation experiments are excluded. Every clip must have its matching JSON sidecar and match the current catalog. Keep source files and all generated files private.

## Choose what to measure

**Consistency** means the normalized outcome agrees in two presentations of the same recording. A pair of identical wrong words and a pair of non-answers each count as consistent. **Correct twice** is stricter. **First-choice accuracy** counts the intended prompt as the first valid result on each presentation. The game can also consider subsequent candidates and reject weak responses. Those policies are outside this test.

The original accessory hears an actual speaker, room and microphone. Replaying identical bytes twice on the PC tests software repeatability with deterministic input. Replaying the same sound twice through the headset also tests noise and positioning. This is not a measurement of pure algorithmic variance or a direct live-player comparison. Two passes are insufficient for estimating the reliability of an individual word.

## Run a locked comparison

Run from the repository root with local `runtime/catalog.json`, derived tables, trained model assets and matching worker programs. The default stores are the adult, Junior and Explorer folders next to the repository. Alternatively provide one `--store PATH` per speaker in the same order to each script. The selected subset is the prompt intersection. Each target must have the same last-used dictionary across speakers. The first pass groups by dictionary and speaker, then sorts by Voice Lab folder. The second reverses that order. This reduces systematic position bias but does not eliminate carryover.

```powershell
$d = "runtime/hardware/my-comparison"
python hardware/compare.py --directory $d --check --mode focus --gain .35
```

The check creates a schedule without contacting the device. Check the trial count, mode and gain first. Use a fresh directory for any changed inputs or settings. The following command plays the clips audibly through the right output. **Take the headphones off before starting** and calibrate at low gain using one prompt with the ordinary bench first.

```powershell
python hardware/compare.py --directory $d --mode focus --gain .35
```

The schedule fixes each source file digest, right-channel signal digest, prompt, speaker number, dictionary, lead, time limit and order. Completed responses are appended immediately to `scores.jsonl`. The host starts each presentation after a 400 ms lead, allows at least 2.9 s from the initial status and at least clip length + 1.8 s in total, and rests 230 ms between trials after both playback and recognition end. Silence and CANCEL are not silently retried. A stopped run can resume from its last complete trial. The strict audit rejects an interrupted part with incomplete transport. Preserve failed parts and use a fresh directory for a formal comparison after a fault.

## Software controls

The C++ command worker in [baseline.cpp](baseline.cpp) expects the corresponding upstream or historical HLE ASR library. For Whisper, compile against [the original upstream baseline](https://github.com/RexTheLost/hey-you-pikachu-recompiled/tree/3550c7c187cc808f841e062f8c7479a4ba395250) with its matching ggml and Whisper targets. For Parakeet, build with `REPLAY_REDUX` and the earlier experimental HLE backend plus its matching runtime. Neither historical binary is bundled. The standalone Zipformer worker is the project's `vru_check` executable. Reply slots use the same ordering for all recognizers. Whisper and Redux receive the game's display names while Zipformer receives complete, unnamed US records.

```powershell
python hardware/software.py $d --whisper PATH_TO_WORKER PATH_TO_BASE_EN_MODEL --redux PATH_TO_WORKER PATH_TO_REDUX_MODEL
python hardware/processing.py $d
python hardware/score.py $d --labels Adult "Age 6" "Age 8"
```

The software runner processes both passes on the original signed mono 16 kHz PCM, then both passes on the processed right channel digitally resampled to the same format. It verifies all stimulus hashes before scoring. The final report requires all three engines. Each engine JSON records model and worker hashes. The optional processing diagnostic is for the fixed focus-mode setup. It replays one pass in several conditions, verifies the reconstructed digital signals and checks that the final condition reproduces the original Zipformer slots.

- `index.html` is a self-contained report with speaker, input, prompt and discrepancy filters.
- `comparison.csv` joins outcomes by trial. `totals.csv` gives counts per speaker and overall (speaker 0).
- `part-*/events.jsonl` is the physical record. `score.py` checks it using the [offline audit](review.py), compares complete loaded lists with each scheduled set, then checks every result against the USB bytes.
- `processing.csv` contains one row per distinct speaker and prompt. Digital test conditions reuse identical crop boundaries. The compression stage alters the relative level of weak frames, including noise.

For this local 33-prompt study the exact settings were `--mode focus --gain .88`. The highest test gain is inappropriate as a default. The benchmark uses known development speakers and target-present lists. It does not estimate false positives outside the vocabulary. An external measurement microphone or split of the same live mic signal would make the acoustic paths more comparable. A future study could use repeated independent live utterances, previously unseen speakers, matched gain, and negative trials in separate cohorts.
