# Hey You, Pikachu! • Windows and Android

Bring your own USA N64 game file (NPGE). The uncompressed big-endian .z64 has SHA-1 `da1a1e47a86720f9d54fb2d2d247480041bda824`. Your device compiles the game routines from the verified ROM into memory at startup. The download contains the host, runtime compiler, address map and offline speech model. It includes no ROM, compiled game routines or save.

## Windows x64

Extract the entire ZIP to a writable folder and run HeyYouPikachuRecompiled.exe. Select the .z64, .n64 or .v64 file on first launch. Keep the DLLs and data folder alongside the program. Your imported game, settings and saves live under data. Back up that folder before upgrading. To update, close the game and extract the new ZIP over the old folder.

Hold Z on the keyboard or LB / left trigger on a controller to talk. Choose the microphone under Input. Press Tab to browse the words available here, type to filter and press Enter to say one. Use the arrows to move, X for A, C for B, Enter for Start and F11 for fullscreen.

## Android arm64

Install the APK and open the yellow microphone icon. Choose the game file in the system picker. A ZIP containing one supported ROM also works. Allow microphone access to use Talk, or select Words to play silently. Keep the app installed to preserve its local save. This fork has a separate app ID from upstream, so existing saves in the other app stay there.

## Talking

Speak one command at a time. A short pause can send a command even if Talk is still held. If you have trouble, try headphones and check Words or Tab for the current vocabulary. Speech recognition runs locally.

[Full controls, troubleshooting and source](https://github.com/Ecksters/hey-you-pikachu-recompiled/tree/main)
