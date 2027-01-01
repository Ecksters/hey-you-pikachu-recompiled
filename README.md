<p align="center"><img src="docs/images/mic.png" alt="Yellow microphone with red cheeks and lightning bolts" width="96"></p>

<h1 align="center">Hey You, Pikachu! Recompiled</h1>

<p align="center">
  Windows x64 · Android arm64 · Offline English voice recognition<br>
  <a href="https://github.com/Ecksters/hey-you-pikachu-recompiled/releases">Releases</a> ·
  <a href="PLAYING.md">Quick start</a> ·
  <a href="docs/testing.md">Voice tests</a> ·
  <a href="docs/vru/README.md">VRU research</a>
</p>

<p align="center"><img src="docs/images/title.png" width="760" alt="Windows title screen with Pikachu waving in the front yard"></p>

Hold **Z** or **Talk** and call Pikachu by name. The game tells the recognizer which words it understands in each scene. You can also use **Tab** on Windows or **Words** on Android to see the list and say a word without a microphone.

This fork of [RexTheLost’s native port](https://github.com/RexTheLost/hey-you-pikachu-recompiled) combines offline Zipformer voice recognition, graphics fixes and Android support. It uses [N64Recomp](https://github.com/N64Recomp/N64Recomp) and [N64ModernRuntime](https://github.com/N64Recomp/N64ModernRuntime). There is no account, cloud speech service or separate speech download.

## Play with your own game file

You need **Hey You, Pikachu! (USA), NPGE**. On first launch select your `.z64`, `.n64` or `.v64` file. The verified big-endian image has SHA-1 `da1a1e47a86720f9d54fb2d2d247480041bda824`. The downloads include the native program and speech model. Supply your own ROM and start a new save.

| Platform | Download from [Releases](https://github.com/Ecksters/hey-you-pikachu-recompiled/releases) | First launch |
|---|---|---|
| Windows x64 | Windows ZIP | Extract **all** files to a writable folder and run `HeyYouPikachuRecompiled.exe`. The package includes the required Visual C++ DLLs. |
| Android 8+ arm64 | Android APK | Install and open the microphone icon. Select the file or a ZIP containing it. Grant mic access for Talk or use Words. OpenGL ES 3.0 or newer is required. GPU compatibility varies. |

Windows keeps the imported game, saves and settings under `data` next to the executable. Back up this folder before upgrading. You can also pass `--rom <path>` on the command line. Android stores these files privately under `io.github.ecksters.heyyoupikachu`. It installs alongside the upstream app and starts with separate storage. Uninstalling removes that app’s data.

## In the game

| First encounter in the forest | Thunder during practice |
|:---:|:---:|
| ![The first microphone lesson](docs/gameplay_forest.png) | ![Lightning strikes the log](docs/images/thunder.png) |
| **Back home** | **At the garden gate** |
| ![Pikachu on the bed with tablet controls](docs/images/bedroom.png) | ![The corrected gray stepping stones](docs/images/gate.png) |
| **Choosing an outing** | **Fishing at Ochre** |
| ![The area selection map](docs/images/map.png) | ![Pikachu fishing with reflections in the pond](docs/images/fishing.png) |

The graphics changes keep electric effects visible, correct the color of the yard stones and restore animated water textures. The input changes keep walking speed consistent when turning diagonally. These captures span Windows and Android development builds.

<details>
<summary>Android controls and graphics</summary>

![Android release candidate running with Talk, Words and the touch controls](docs/images/android.png)

Use **Hide** to clear the touch controls and **Show** to bring them back. Game audio drops during capture and returns as recognition begins. The Android build tries RT64 with Vulkan, can load Turnip on compatible Adreno devices and falls back to GLideN64 on OpenGL ES. The first launch can take longer while shaders compile.

[Android setup and renderer selection](docs/android.md) · [Galaxy Tab S5e tests](docs/tablet.md)

</details>

## Talking to Pikachu

Choose a microphone in **Input → Microphone** on Windows. Speak one command at a time. A short quiet pause can send the command while you’re still holding Talk. If the game hears the speakers, try headphones. The game controls the speech bubble through its regular voice interface.

The offline recognizer searches the current vocabulary. After an ordinary miss, it can retry quiet speech and common childhood pronunciation variants. It uses the sound of the current utterance without asking for an age or a voice profile.

### How well does it work?

We replayed **683 final takes from two adults and four children aged 4, 6, 8 and 10**. Adaptive Zipformer matched **671 (98.2%)**, compared with 629 for Whisper and 614 for Parakeet Redux. These are development recordings. The scores describe whole-file replay, and live microphone timing can change the outcome.

[Results by speaker and missed command](docs/testing.md) · [All 458 prompts](docs/command-results.csv) · [Timing and implementation](docs/voice.md) · [Original VRU measurements](docs/vru/hardware.md)

## Windows controls

| Keyboard | Controller | N64 |
|---|---|---|
| Arrow keys | Left stick | Analog stick |
| X | A | A |
| C | B / X | B |
| Z | LB or left trigger | **Z — talk to Pikachu (mike switch)** |
| A / S | Y / RB, right trigger | L / R |
| Enter | Start | Start |
| I J K L | Right stick | C buttons |
| T F G H | D-pad | D-pad |
| **Tab** | — | open the **word picker** |
| F11 / Alt+Enter | — | fullscreen |

Press **Tab** to search the current vocabulary. Press Enter or double-click to say a word. The menu bar also lets you select a controller, adjust audio, change rendering resolution and open the save folder.

## Building from source

Players can use the release packages above. Developers generating the native code need their own verified `rom/baserom.us.z64`. The Windows toolchain uses Visual Studio 2022 Build Tools, Windows SDK 10.0.22621, clang-cl, CMake, Ninja, Python and Git Bash.

1. Run `git submodule update --init --recursive` and `sh tools/apply_patches.sh`.
2. Build N64Recomp from `lib/N64ModernRuntime/N64Recomp` under `build/n64recomp` and install spimdisasm into `.venv`. See [porting notes](NOTES.md) and [the regeneration script](tools/regen.sh).
3. Run `sh tools/regen.sh`, then `tools\build.bat Release` in a Windows developer shell.
4. Run `tools\package.ps1 -SkipBuild` in PowerShell to package Windows, or follow the [Android build and signing steps](docs/android.md). Set `HYP_CRT_DIR` if your x64 Visual C++ redistributable files live outside the standard VS 2022 path.

The first build downloads and verifies pinned voice components. [Speech tests](docs/voice.md#building-and-checking) exercise the endpoint, record parser and adaptation. The [VRU reference](docs/vru/README.md) covers English records, protocol observations, hardware measurements and research tools.

## Licensing
This project is licensed under the **GNU General Public License v3.0**; see [COPYING](COPYING). Parts of `src/main` are adapted from Zelda64Recomp (also GPL-3.0).

Speech recognition uses [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx), ONNX Runtime and the [Zipformer keyword model](https://k2-fsa.github.io/sherpa/onnx/kws/pretrained_models/index.html). See the [third-party notices](src/vru/zipformer/licenses).

The game and its artwork belong to their respective rights holders. The screenshots illustrate the port. Generated game sources and the ROM stay out of the source tree. Release programs contain compiled native code and require the player’s own ROM at runtime.
