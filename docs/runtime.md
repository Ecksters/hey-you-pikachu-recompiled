# Building game code on the player's device

The Windows EXE and Android native library contain the port, the N64Recomp live backend, host replacements for system calls and **address metadata**. The player supplies the instruction bytes. The same path runs on Windows x64 and Android arm64.

## What happens when you launch

1. **Import.** Select the US NPGE image on the device. N64ModernRuntime normalizes the byte order and checks the expected ROM hash before keeping a local copy. Android can extract a supported file from a ZIP. A failed check prevents compilation.
2. **Translate.** [Startup](../src/main/main.cpp) loads the verified image. [The live compiler adapter](../src/main/register_overlays.cpp) constructs N64Recomp functions directly from that image and the symbol boundaries. LiveRecomp uses SLJIT to emit native instructions into process memory. It creates 2,545 slots across 25 sections, including host callbacks. The slot count includes replacements, so it exceeds the number of translated routines.
3. **Run.** The overlay loader registers the appropriate scene when the game loads it. Host callbacks still provide system services, voice recognition, the motion player and diagnostics. The development tick runs at entry to the same game-thread function that previously had an internal hook.
4. **Audio.** [The audio RSP interpreter](../src/main/audio_rsp.cpp) reads the audio microcode from the verified image on its first task. It handles the instruction subset used by this game, including vector operations, branch delay slots and synchronous DMA. It uses the runtime’s RSP vector implementation.
5. **Close.** Native game instructions disappear with the process. The game file, saves, settings and device-specific graphics caches can persist. Later launches reuse the validated file and regenerate native code in memory. There is no server, remote build or separate compiler installation.

## What goes into a build

[The layout tool](../tools/runtime_layout.py) reads [the symbol map](../syms/hyp.syms.toml) and [host rules](../syms/runtime.txt). Its output lists section locations, entry addresses, sizes and host handler pointers. It does not read a ROM. The static recompilation tools remain available for private development and comparison. Their generated game sources, generated RSP routine and static library are absent from the release build graph.

CMake runs [the package check](../tools/check_runtime_build.py) after linking a Ninja host. It rejects references to the static game library, generated audio routine and build-time ROM in the graph, requires the live path and records a digest of the host. Both packaging scripts recheck that digest and graph. This catches stale outputs from the former build. The digest is a local build check, separate from release checksums.

## Verification and limits

- Build with `rom/`, `RecompiledFuncs/` and `rsp/n_aspMain.cpp` absent. Select a ROM only when starting the resulting application. A clean Windows package should open the picker. After import, diagnostic output includes `[rom] built 2545 slots in 25 sections locally` followed by overlay registrations.
- Test a normal Windows launch without an attached console too. The GUI directs missing standard streams to a null sink, since the recompiler logs an informational message on startup.
- During development a private Windows comparison ran the original static audio routine and the interpreter on identical task inputs. Exit reasons and all 4 KiB of RSP data memory matched on at least 650 startup tasks. This checks the tested tasks only. The comparison harness and reference routines are excluded from the release.
- The Android check used an Android 14 emulator with ARM translation. A fresh install imported a US image on the device and opened the active word picker. An upgrade kept the imported file. ARM translation, GPU drivers and device policies on executable memory can affect compatibility. The earlier [tablet results](tablet.md) cover the rendering work before the runtime compiler change.
- A complete playthrough, hardware-wide performance comparison and native Android microphone retest remain open. The [recording benchmark](testing.md) measures the voice implementation separately.
