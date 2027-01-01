# English VRU hardware bench

> Research archive. These are the tools and procedures used for the [English VRU measurements](../docs/vru/hardware.md). Examples assume the original standalone lab layout. Full replays depend on local catalogs, recordings, historical comparison binaries and the standalone `vru_check` worker. The game builds independently of this directory.

For paired real-device and software tests, see [comparing recognition and repeatability](COMPARISON.md).

This host speaks Joybus through a Raphnet Dual N64 to USB v3.4. It can run the physical accessory without another controller, an emulator, a game process or a modified input plug-in. Use the [hardware results](../docs/vru/hardware.md) and [protocol](../docs/vru/joybus.md) alongside the code.

## Game-controlled tests on Windows

See [the measured in-game timeline](../docs/vru/experiments.md). The separate frontend `m64.py` loads the [Mupen64Plus 2.6.0 Windows x64 bundle](https://github.com/mupen64plus/mupen64plus-core/releases/tag/2.6.0) and a test plug-in built from `m64_bridge.c`. Compile with an x64 Windows Clang toolchain, using the core source's src/api headers. Place probe.dll with the bundle DLLs. Install the bench requirements plus Pillow. Use absolute paths if your working directories differ.

```powershell
clang -O2 -shared -I ../../work/vru-mupen/src/api hardware/m64_bridge.c -o ../../work/m64-win/Release/probe.dll -fuse-ld=lld
python hardware/m64.py raw --hold 3
python hardware/m64.py core --busy 1.1
```

The first command after compilation uses the real device with no playback. The second uses simulated speech timing and a fixed successful result. The frontend accepts `--bundle` and `--data` for the directory of DLLs and the portable recomp data folder respectively. It loads the user's US 1.0 ROM and works from a copy of the save. It sends Start at 13 s then Z at 23 s. Use a save past the first interaction. It disables emulator audio. **Only raw mode with --play sends audio** to the configured right ear cup. Use the original mic inside the cup and keep the headphones off your ears. The harness does not adjust the mixer.

For a paired run, substitute your own paths below. Use a final 16 kHz mono PCM16 clip. Omit --gap for natural speech. A 200 ms insertion at 510 ms is specific to the test take. Replace RAW, CORE and NATIVE with the printed run folder names. The final viewer assumes this 200 ms test and the 3.7 s hold. Its explanatory text describes the original captures.

```powershell
python hardware/m64.py raw --play pikachu.wav --gap 200
python hardware/m64.py core --replay runtime/hardware/RAW/trace.jsonl
python hardware/bubble.py pikachu.wav --lead .4 --focus-gap 200
python hardware/bubble_view.py runtime/hardware/RAW runtime/hardware/CORE runtime/hardware/NATIVE
```

The replay uses a complete, unmasked set 0 upload and simple 1 → 5 → 0 responses. It feeds the recorded speech intervals and result fields into Mupen's controller implementation. It cannot force CANCEL through the speech bit. An earlier direct bench events.jsonl with --trial N is also accepted. The native run requires the recomp's HYP_CONTROL, micreopen, fbshot and snapshot support and SDL disk audio. It makes an isolated copy of the portable game and reads snapshots without modifying them. Game runs are local and can occupy hundreds of MB. Keep snapshots, the copied ROM, save, private clips and images out of version control.

## Setup

Run the commands from the Zipformer VRU repository root. Use 64-bit Python 3.11+ on Windows. The local setup has Python 3.14, hidapi 0.16, sounddevice 0.5.6, NumPy 2.5.4 and SciPy 1.18.1. Close emulators, adapter management software and other instances first. The host supports one USB device with ID 289B:0036, vendor interface 1, firmware tested on 3.4.0. Both sockets are probed for the VRU type. Use only the English unit for these tests.

```powershell
python -m pip install -r hardware/requirements.txt
python hardware/bench.py probe
python hardware/bench.py --outputs
python -m unittest discover -s hardware
```

Probe sends identification on both sockets and reads the VRU status. No sound is played. Other device commands need the [local US tables](../docs/vru/sources.md) in `runtime/vru-reference/derived`. The tests need neither hardware nor the tables. The bench imports the reference protocol decoder and keeps raw captures under the ignored `runtime/hardware` directory.

## Silent tests

```powershell
python hardware/bench.py load --set 0
python hardware/bench.py load --all-sets
python hardware/bench.py capacity --ids 213,46,44,58,387,108
python hardware/bench.py boundary
python hardware/bench.py run --prompts silence --limit 12000
```

Capacity requests up to 255 copies of each row independently. Boundary tests mix short and long records around the observed limit. Both expect a storage error only where predicted. Use `load --ids 44,45,46` for a custom ordered dictionary. All indices start at 0. The dictionary is volatile. A warm probe after an overflow can still show 0100. A fresh initialization and clear should recover.

## Acoustic tests

Keep the headphones off your ears. Seat the original VRU mic by the right driver. Start at a low level. The script never adjusts the Windows mixer, opens an audio input, or falls back to another output. By default it selects the exact stereo WASAPI endpoint `SPDIF Interface (2- USB Advanced Audio Device)`. Override with `--output` and an exact name printed by `--outputs`. Left samples are zero. Playback is audible and the user controls system volume.

```powershell
python hardware/bench.py run --prompts pikachu --gain .25
python hardware/bench.py run --prompts thunderbolt --wav ../02-thunderbolt.wav --gain .35
python hardware/bench.py run --prompts thunder,thunderbolt,thunderbolt,thunder --rest 100 --mode focus --gain .45
python hardware/bench.py run --plan hardware/slots.plan --mode focus --gain .45
python hardware/bench.py run --plan hardware/timing.plan --mode focus --gain .45
python hardware/bench.py run --prompts pikachu --split 510 --gaps 420,450,480,510,540 --mode focus --gain .45
```

The default store is `../VRU Recordings`. Use `--store` with another local Voice Lab store. Folder names follow `000-pikachu`. Only the latest timestamped WAV is used. `--wav` accepts an individual mono or stereo 16-bit PCM file up to ten seconds. Specify one prompt to label that trial. Names should match the normalized catalog prompt to report rank. An unrelated word is a valid negative test.

Plain mode mixes to mono, resamples to 48 kHz, normalizes peak, trims quiet margins and applies the requested digital gain. Focus also applies a 350 Hz high-pass filter and dynamic compression to help a weak headphone-to-mic link. This alters the speech. Keep processing fixed for comparisons. The local diagnostic runs used focus at .88 after calibration. That value is specific to this setup. `--speed` changes rate and pitch together. `--split` is in milliseconds from the **original WAV start** and must be adjusted for each recording. A positive gap uses short fades at the splice. The timing plan's 510 ms position belongs to one local take.

## Designing runs

Plans are JSON arrays. Each case can override `set`, `ids`, `enable`, `prompts`, `mode`, `gain`, `speed`, `lead`, `limit`, `rest`, `split` and `gaps`. Use integer arrays for indices and gaps. Choose one prompt for a gap sweep. `load` as a prompt skips playback and recognition. An unchanged dictionary and mask are reused between listens. Change the mask to force a reload. The host translates the positive list in `enable` to exclusion bits on the wire. `--repeat` repeats the entire sequence. Example:

```json
[
  {"ids":[44,45,46], "prompts":"thunder,thunderbolt"},
  {"ids":[45,44,46], "enable":[0,1], "prompts":"thunderbolt"},
  {"set":0, "prompts":"silence", "limit":3000}
]
```

Times use milliseconds. The host waits `lead` after the first start status, then plays once. At `limit` it sends stop if recognition is still pending. A canceled onset can become receptive again. Playback always finishes before the next trial, even after an early result or stop. `rest` adds a further delay. The host never injects a Z event or claims to measure a game-side animation.

## Evidence and recovery

Each invocation prints its local directory. Use `python hardware/review.py runtime/hardware/RUN` with one or more actual directory paths. The offline audit checks sequence, lengths, CRCs, registration bytes and order, masks, result fields, slot eligibility, and capacity events against the local catalog. It prints the intended prompt's first valid rank. Inspect counts and all pairs for ambiguous results. For a result, a negative end delta means the terminal status arrived before estimated playback completion. Timings include USB scheduling, polling and WASAPI clock uncertainty.

- `events.jsonl` contains raw bytes, response flags, send and completion times in milliseconds, device events, ordered IDs, trial settings and decoded responses. An empty second socket can return a timeout flag during discovery. Failed or interrupted runs preserve partial evidence.
- `trials.csv` is updated after each complete trial. It includes the normalized stimulus and source hashes, status transitions, level, relative strength, duration, warning bits and all five ranks where available. Blank values mean unobserved. Check audio errors before using a run. Keep these files and all speech local.
- Ctrl+C uses cleanup handlers to stop an active listen, close the audio stream and resume normal adapter polling. After an abrupt process termination use `python hardware/bench.py resume` or reconnect the adapter. No persistent device configuration or firmware changes are made.

The transport follows Raphnet's [device table and HID exchange](https://github.com/raphnet/gcn64tools/blob/12d5555e461255e3a268030a4db1fe6b670190ba/src/rntlib/raphnetadapter.c), [block I/O format](https://github.com/raphnet/gcn64tools/blob/12d5555e461255e3a268030a4db1fe6b670190ba/src/rntlib/gcn64lib.c) and [request numbers](https://github.com/raphnet/gcn64tools/blob/12d5555e461255e3a268030a4db1fe6b670190ba/src/rntlib/requests.h).
