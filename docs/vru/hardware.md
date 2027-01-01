# Measurements from an English VRU

The [standalone bench](../../hardware/README.md) uses a physical English unit and its original microphone, Raphnet Dual N64 to USB v3.4 firmware 3.4.0 on socket 2, and the right channel of a USB Advanced Audio headset. No controller, emulator, game executable, trained model or HUD participates. All results here come from that one accessory. Captures remain local under `runtime/hardware`. The directory suffixes below identify the runs. See [the remaining game-side experiments](experiments.md).

## What the hardware accepted

- **All 43 NPGE sets**, 2,053 registrations in game order. The offline audit checked 14,554 completed transactions including discovery, initialization, uploads, status and checksums in run `042711-760489`. A successful upload verifies format and capacity. It does not show that the accessory can recognize every entry acoustically.
- **255 entries** for repeated short records. The best model for these US tests is a separate budget of **2,496 units per dictionary**. Charge one plus the second halfword of each English record (sound-index count). Do not charge the frame sum, checksum, registration envelope or Japanese semisyllables. This is an empirical constraint, not a physical memory map.
- On overflow the status reply was `00 01 85`, data 0100 little-endian plus CRC. The next warm connection could still report 0100 before initialization. After the converter writes and configuration command 1, the unit returned 0001. A new clear allowed registrations again. The harness performs a warm initialization. It does not issue a console PIF channel reset or characterize cold electrical timing.

| Repeated NPGE row | Frames | Indices | Accepted out of 255 | Cost used |
|---|---:|---:|---:|---:|
| 213 | 5 | 2 | 255 | 765 |
| 46 | 12 | 4 | 255 | 1,275 |
| 44 | 27 | 12 | 192 | 2,496 |
| 58 | 46 | 21 | 113 | 2,486 |
| 387 | 39 | 14 | 166 | 2,490 |
| 108 | 26 | 9 | 249 | 2,490 |

Rows 387 and 108 each reached 6,474 frames. This rules out the initial estimate of 5,200 frames from rows 44 and 58. In the mixed test 113 copies of row 58 plus row 108 cost exactly 2,496 and succeeded. Changing the last row to 39 cost 2,497 and failed. Putting row 39 first failed on the last 58 instead. Row 41 as the final word failed at 2,498. Separately, 249 copies of 108 followed by 45 failed at 2,497. See `043147-038500`, `043214-786731`, `043238-402553` and the repeated boundary run `043333-647887`. Run `python hardware/bench.py boundary` to retest.

## Masks, duplicates and unused ranks

A set bit on this English device **excludes** the slot. For slot i, byte `i >> 3`, bit `i & 7`, **zero allows**. Pack the bytes in increasing order. Add a trailing zero byte for odd byte lengths. The 40-byte payload is right-aligned with `04 00` immediately before the padded mask. Poll after each 20-byte block. With 153 and 161 slots the first block produced status 0080 and the second 0000. Preserve the intermediate state. Its exact meaning remains unknown.

The tests held the stimulus and word constant and varied only the eligible duplicate positions within each list size. All reported valid ranks below had identical distances within their trial. Unused ranks were slot 7FFF with nonzero, varying distances. Preserve them outside the valid prefix. The test confirms ascending tie order for these duplicate rows only.

| Loaded copies of row 0 | Final four payload bytes | Valid slots in returned order | Distance |
|---:|---|---|---:|
| 1 | No mask | 0 | 647 |
| 5 | No mask | 0, 1, 2, 3, 4 | 666 |
| 5 | 04 00 17 00 | 3 | 673 |
| 10 | 04 00 7E 01 | 0, 7, 9 | 678 |
| 10 | 04 00 FD 02 | 1, 8 | 678 |

See `042832-013434` and [slots.plan](../../hardware/slots.plan). An earlier trial (`042801-809073`) used the opposite polarity and reversed pairs. It is preserved as a failed hypothesis. Review its wire bytes directly. The current verifier deliberately rejects those masks. On a larger list of 153 copies of row 46, only slots 0, 143, 144 and 152 returned. With 161 copies, only slots 0, 15, 16 and 160 returned, crossing the 20-byte block boundary (`043102-194871` and `043116-919789`). The spoken probe was deliberately unrelated to row 46. Its return shows the risk of a forced choice.

## Speech timing and cancellation

Runs `042854-006544` and `042929-618732` used set 0 and the same adult final “Pikachu” take. The host used focus processing, .88 gain, normal speed, a 400 ms lead, and inserted a digital pause at 510 ms in the source file with 5 ms edge fades. Each pause was tested once. No Z command was sent. All speech trials below followed 1 → 5 → 0 and a result read.

| Inserted pause (ms) | Device duration (ms) | Terminal status relative to estimated playback end (ms) |
|---:|---:|---:|
| 0 | 1,040 | +471 |
| 200 | 1,232 | +472 |
| 400 | 1,424 | +466 |
| 420 | 1,456 | +477 |
| 450 | 672 | −350 |
| 480 | 672 | −378 |
| 510 | 672 | −402 |
| 540 | 672 | −446 |
| 600 | 672 | −499 |
| 800 | 656 | −705 |

The first fragment alone could yield a valid “Pikachu” result. Looking at the winner alone would have missed the split. The effective boundary was between 420 and 450 ms **for this splice**. The acoustic gap includes the surrounding syllables, speaker response and room noise. Neither this nor the roughly 470 ms trailing delay establishes an exact firmware timer. Every duration in this sweep is divisible by 16 ms.

An idle 12-second listen remained at 1 until manual stop. Stopping 800 ms into a trial while BUSY yielded status 0 without a result read. The next listen returned a fresh response. No spontaneous idle timeout was observed within that window. The test cannot determine how long the game permits holding Z.

## Recognition caveats

With the full 59-slot set an adult “Thunder” returned slot 45 first at distance 679, level 147 and warning 0400. “Thunderbolt” then went 1 → 5 → 3 and stayed pending until host stop. In a separate run the original split WAV returned an unrelated first choice at level 168. Several initial lower-gain trials canceled. Relative timing and mask behavior were easier to reproduce than transcription accuracy. No controlled fan measurement, calibrated SPL or direct microphone waveform was available. The acoustic path and processing can bias the results. These trials cannot rank the real VRU against Zipformer.

## Paired replay of 33 shared commands

The [comparison scripts](../../hardware/COMPARISON.md) exercised 99 final takes from one adult and children aged six and eight. Each speaker contributed the same 33 prompts with the same ordered dictionary per prompt. The second pass reversed the first. We checked all 52,759 completed USB transactions against the expected packet format and registrations. No playback errors were reported. The private run is `runtime/hardware/paired-33`. Its local `index.html` contains per-speaker results, ranked choices and processing controls.

These are measurements of the entire path, including playback and room acoustics. Only the hardware used the original mic. The software replays used the corresponding digital signal downsampled to 16 kHz. Each software worker also received the original final takes in a separate control. The speakers were known during Zipformer development. One recording replayed twice tests repeatability on a fixed utterance, not variation between independently spoken commands.

| Input and system | First choice correct / 198 | Wrong | None | Same outcome / 99 pairs | Correct twice / 99 |
|---|---:|---:|---:|---:|---:|
| Headset to English VRU | 95 | 97 | 6 | 95 | 47 |
| Processed signal to Zipformer | 114 | 4 | 80 | 99 | 57 |
| Processed signal to Whisper | 124 | 20 | 54 | 99 | 62 |
| Processed signal to Redux | 136 | 8 | 54 | 99 | 68 |
| Original WAV to Zipformer | 194 | 0 | 4 | 99 | 97 |
| Original WAV to Whisper | 185 | 10 | 3 | 98 | 92 |
| Original WAV to Redux | 172 | 6 | 20 | 99 | 86 |

- The physical device gave the same wrong command twice on 45 pairs. Of 192 result packets, 130 reported a level below the game's 200 threshold. The intended word appeared at some valid rank on 131 trials, including 36 below first place. The game could apply further checks. These results use the first valid choice before gameplay policy.
- First-choice hardware scores for the adult, six-year-old and eight-year-old were 38, 24 and 33 out of 66. The eight-year-old's Thunder and Thunderbolt were correct on both passes. Adult Thunderbolt yielded two cancellations. Six-year-old Thunderbolt returned Ambrella twice. Duplicate and alternate pronunciations count together.
- The high-pass filter and compression used to improve acoustic pickup affected the recognizers. On one digital pass, Zipformer scored 97/99 on source files, 87 after normalization and resampling, 84 after also trimming, 87 with trimmed high-pass audio, 63 with trimmed compression alone, and 57 with both. The last condition reproduced the compared slots exactly. Do not transfer this processing to the game based on microphone pickup alone.
- The 198-trial comparison used acoustic coupling only. The separate electrical check below used different processing and gain.

## Direct cable check

With the headphone end of a V-Moda BoomPro connected to the accessory, the inline wheel was at maximum and Windows reported 40% on both channels (−12.79 dB). The Windows endpoint meter followed the requested left peaks with zero on the right. This measures the digital path before the master volume. Actual voltage, DC bias and pin contact at the VRU were not measured. Recognition does not establish electrical compatibility.

The probe used the adult final take in set 0, peak-normalized and trimmed, without focus processing. Silence stayed at state 1. The first sweep from −60 through −30 dBFS did not trigger BUSY. The metered runs were saved separately as `left-meter-20270101-045257`, `left-meter-20270101-045318` and `left-meter-20270101-045348`.

| Prompt | Digital peak | First choice | Level | Relative strength |
|---|---:|---|---:|---:|
| Pikachu | −24 dBFS | Canceled | — | — |
| Pikachu | −21 dBFS | Pikachu6, canceled, Pikachu2 | 435, —, 455 | 6, —, 6 |
| Thunder | −21 dBFS | Two cancellations | — | — |
| Thunderbolt | −21 dBFS | good-bye twice | 468, 473 | 6, 6 |
| Pikachu | −18 dBFS | Pikachu6 | 497 | 9 |
| Pikachu | −15 dBFS | Pikachu3 | 539 | 16 |

All six result packets carried 8000 (noise warning). This is a response field, separate from a status poll. The raw relative field is in device units. No cause of the low values was established. Exclude these calibration runs from recognizer accuracy comparisons. The quiet probe script covers only the initial low-level sweep.

### AUX cable and generated speech controls

The same output and mixer settings were used with a plain AUX cable. In runs ending 050438, 050514 and 050535 the matching stimulus hashes agreed with the BoomPro runs. Detection again began with cancellation at −24 dBFS and a Pikachu result at −21. In the six-word sequence Thunder canceled twice, Thunderbolt returned good-bye twice, and Pikachu canceled once and matched once. All six AUX result packets, including calibration, still carried 8000.

The next two runs (050730 and 050802) held the AUX connection, −15 dBFS digital peak, 40% Windows output, uncompressed playback and dictionary 0 fixed. Local Qwen3-TTS 1.7B Base generated Pikachu, Thunder and Thunderbolt using two existing Migo profiles with seed 314. These clips bypassed the original recording microphone. The second pass reversed the nine trials. A final control gated low-level portions of the adult WAVs (10 ms RMS, −34 dB relative to peak with a 5 ms smoothing window). It silenced about 21–27% of each trimmed clip. The gate also changes weak speech sounds and does not remove concurrent noise.

| Source | Correct first choice | Noise warning |
|---|---:|---:|
| Adult final takes | 4/6 | 6/6 |
| Dr. Migo synthetic | 5/6 | 6/6 |
| Math instructor synthetic | 2/6 | 6/6 |
| Adult gated | 2/3 | 3/3 |

**Warning audit.** Count bit 8000 of the little-endian warning halfword at response offset 04 in completed 09 transactions. The 198-trial acoustic study yielded 192 results. There were 125 clear, 65 with 0400 (weak input), two with 4000 (fit) and zero with 8000. Six canceled listens had no result to inspect. Another 36 earlier acoustic results also lacked 8000. In contrast, all 33 wired results had 8000 (6 BoomPro, 6 AUX calibration, 21 AUX speech controls). The paired acoustic median relative strength was 7,617, compared with 9 across wired results. These are device units.

The recording microphone is unnecessary to reproduce this warning. The common wired path deserves investigation before interpreting its recognition scores. Analog loading, DC bias, grounding, connector wiring and other differences in the input conditions were not isolated. The meter and the warning bit cannot diagnose the electrical cause.

### Same-interface loopback control

In the local run `loopback-20270101-051042`, the same AUX cable returned the headphone output to the USB Advanced Audio Device's microphone jack. The VRU and Raphnet were outside this loop. The same Windows output remained at 40%, with mic input at 75% (+15.74 dB). Capture used 48 kHz mono WASAPI exclusive input. The shared-mode input reported duplicate channels and unusually low idle levels, so it was excluded. Use [noise_check.py](../../hardware/noise_check.py) with `--capture` for a four-second idle measurement. Only summaries and spectral powers were saved from this check.

- Connected idle RMS was about −80.4 dBFS. The 58–62 Hz and 118–122 Hz bands measured −101.9 and −105.5 dBFS respectively. No prominent mains hum appeared.
- Only the right channel produced a detectable return. A right-only 997 Hz tone tracked 1 dB per dB of change across −60 to −15 dBFS peak sent. At −21 dBFS peak, the return was −27.0 dBFS RMS with −80.6 dBFS residual after subtracting a fitted fundamental. No clipping was observed.
- The adult Thunderbolt take at −21 dBFS peak returned −36.0 dBFS RMS on the right, about 44 dB above idle. Left-only playback measured −80.2 dBFS during the stimulus window. The earlier wired VRU tests received left-channel playback. This control cannot establish the noise or contact arrangement of that path. A channel breakout routing the left output to the same measured input would provide a more direct comparison.

### Channel isolation at the VRU

After reconnecting the AUX cable to the English accessory, runs `aux-channel-20270101-051526` and `aux-channel-20270101-051606` tested each output independently. The Windows meter showed zero on the unused channel. Both output channels had equal mixer levels at 40%. Tests used plain playback, set 0 and the same final takes as the wired checks. Both silent controls stayed in state 1.

- Right-only Pikachu produced no BUSY state at −60, −48, −36, −30, −27, −24 or −21 dBFS peak. Left-only Pikachu stayed at 1 at −30, then entered BUSY and canceled at −24 and −21.
- Thunderbolt at −21 dBFS ran left, right, right, left. Only the two left trials returned results. Both selected Pikachu6, with levels 565 and 570, relative strength 6 and warning 8000. Both right trials remained at 1.

The USB mic input and the English VRU responded to different channels in this setup. The matched trials argue against leakage from left into a more sensitive right input causing the previous detections. A software meter cannot determine the jack's electrical pinout or the cause of the noise flag.

## Comparison with Mupen64Plus

The [core VRU implementation at eb40331](https://github.com/mupen64plus/mupen64plus-core/blob/eb403312affbf1e17ad3338367e9a998b2dc90a0/src/device/controllers/vru_controller.c) is useful for reviewing a controller emulator. The raw adapter bench does not call it.

- [Reset and polling](https://github.com/mupen64plus/mupen64plus-core/blob/eb403312affbf1e17ad3338367e9a998b2dc90a0/src/device/controllers/vru_controller.c#L68-L139) select initial 0 for Japan/demo and 1 elsewhere from ROM metadata. Input bit 0020 drives simulated voice onset and release. The real English unit detects sound and finishes on its own. A warm probe can retain the previous session's state.
- [Registration](https://github.com/mupen64plus/mupen64plus-core/blob/eb403312affbf1e17ad3338367e9a998b2dc90a0/src/device/controllers/vru_controller.c#L143-L192) buffers writes, interprets them on 0B and passes the US unit count and indices to the plug-in. Its mask comment says the opposite of the measured wire polarity and the handler is unfinished. Preserve raw headers and checks for faithful validation.
- [Configuration and results](https://github.com/mupen64plus/mupen64plus-core/blob/eb403312affbf1e17ad3338367e9a998b2dc90a0/src/device/controllers/vru_controller.c#L195-L242) use CRCs 4E and EF to recognize start and stop, then delegate recognition fields to a plug-in. Match actual payloads when writing a host. The 36 data bytes plus checksum agree in size. Verify raw prefix bytes `80 00 0F 00` and trailer `40 00` directly when porting integer stores between host byte orders.
