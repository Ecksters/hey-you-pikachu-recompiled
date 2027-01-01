# Android port

The arm64 APK runs the recompiled game and Zipformer. It tries RT64 with Vulkan
first and can fall back to GLideN64 with OpenGL ES 3.0 or newer.

## Build (Windows host, Git Bash)

1. Build the Windows version once (`tools\build.bat`): the Android build runs its
   `build/win/file_to_c.exe` on the host to embed RT64's shaders.
2. `tools/apply_patches.sh` (RT64 patch 0003 makes RT64 cross-compile for Android).
3. `sh tools/build_android.sh` → `build/android/libmain.so` (NDK 28, arm64-v8a, API 26).
4. `sh tools/package_android.sh` → `build/android/HeyYouPikachu.apk` (no Gradle: aapt2,
   javac, d8, zipalign, apksigner with the Android debug key).

Needs the Android SDK (`D:/AI/tools/android-sdk`: build-tools 36.1.0, platform 35, NDK
28.1.13356709), JDK 21, cmake + ninja, and SDL2 2.30.3 source in `android/third_party/SDL2`
(not in git; the official release zip, unpacked). Two local edits to that SDL copy:
`src/sensor/android/SDL_androidsensor.c` uses `ALooper_pollOnce` (NDK 28 removed `pollAll`). `android/sdl2-aaudio-xrun-log.patch` (apply in `android/third_party/SDL2`) only logs AAudio output under-runs to log.txt. The microphone is SDL's capture device, opened once and never reopened on Android: every build that reopened it (0.10) or replaced it with an app-side AudioRecord (0.11-0.13) crackled.

## How it fits together

- `android/src/com/hyprecomp/pikachu/`
  - `LauncherActivity`: first start only: pick the ROM (Android file picker, copied to
    `files/baserom.us.z64`; the game validates it, keeps `files/data/hyp.n64.us.1.0.z64` and
    deletes the copy, a wrong file is deleted too so the next start asks again), unpack the
    bundled speech assets to files/data/models/zipformer and ask for microphone permission.
    The Words picker remains available without permission.
  - `HypActivity`: SDL's activity (loads `c++_shared`, `SDL2`, `main`) + the controls overlay.
  - `ControlsView`: on-screen N64 controller over the edges of the picture, multi-touch:
    stick, TALK (= Z, hold and speak), A, B, C buttons, L, R, Start, Words, Hide. Shows what
    the mic heard. `HypNative` = the JNI calls (`src/android/android_glue.cpp`).
  - Words: a list of the words the game listens for right now (grouped); tapping one says it.
- Native: `program_dir()` is the app's files dir; graphics are set to 2x N64 resolution, 4:3,
  no MSAA, high-precision framebuffer off (menu.cpp's non-Windows `attach`). Zipformer uses one CPU thread.
- Back gesture is trapped (it would close the game); leave with Home.
- Background: SDL's APP_WILLENTERBACKGROUND pauses the runtime (patch N64ModernRuntime/0003:
  no VI/AI events, game clock shifted by the paused time) and the audio; on return RT64
  rebuilds its Vulkan surface from SDL's new ANativeWindow (patch rt64/0003). If Android
  kills the process in the background, the game still starts over (no save states).
- Full screen: the game activity lays out under the system bars and camera cutout.
  Clock and battery are drawn top-left. On Android and Windows, RT64 patch 0009
  fits the US game's active 279 by 199 pixels inside the window. The 320 by 240
  buffer includes a 20-pixel border at the top and left and 21 pixels on the
  other two sides. The original projection keeps its proportions. Wide screens
  show side bars, narrower windows can retain some space above and below.
  The patch affects windowed mode too. Other framebuffer sizes use RT64's normal VI path.

## Vulkan driver selection

SDL opens the system Vulkan loader first. On arm64 Android 9 and newer, the app
checks a single Qualcomm Adreno GPU for swapchain, descriptor indexing (partially
bound, variable descriptor count, runtime arrays and non-uniform sampled images)
and scalar block layout. When an Adreno driver lacks one of these, the app tries
the bundled Mesa Turnip driver through [libadrenotools](https://github.com/bylaws/libadrenotools).
Other GPUs, inconclusive probes and devices that already pass use the system driver.
If Turnip fails the same probe, RT64 tries the system driver. A failed RT64
setup then selects OpenGL ES. Driver support varies by device.

The Android CMake configuration runs `tools/prepare_turnip.py`. It caches SHA-256
verified loader sources and a [third-party Turnip ARM64 build](https://github.com/K11MCH1/AdrenoToolsDrivers/releases/tag/v26.0.0-rc07)
in `build/android/turnip`. The APK contains the libraries and license notices.
Selection is local to the game process. No root access or system driver changes
are required. RT64 uses the selected loader for both initial surface creation and
resume. Look for `[vulkan]` and `RT64 diag: GPU` in `files/data/log.txt`.

## GLideN64 fallback

If SDL cannot create a Vulkan window, the app retries with an ordinary window
and goes straight to GLES. The same GLES renderer handles RT64 setup errors.
To force this path for testing, add the following inside the manifest's
`<application>` element and repackage the APK.

```xml
<meta-data android:name="SDL_ENV.HYP_GFX_API" android:value="gles" />
```

Android CMake fetches [GLideN64](https://github.com/gonetz/GLideN64/tree/a04081ad6a966a9413bea63a55f502e0dc98bb18)
with a pinned archive hash. The APK includes its GPLv2 license notice. Review
licensing and corresponding source requirements before distributing a build.
The graphics thread owns the EGL context and recreates the window surface on
resume. The host passes display lists and VI registers to the upstream renderer,
including its F3DAM and L3DEX2 handlers. It draws at 2x native resolution, fits
the active picture, and swaps on VI origin changes. Look for `[glide]` in the log.

On a cold start the host seeds GLideN64's v5 combiner key list for the US title
screen, speech and electric attacks. Compilation takes extra time at startup.
GLideN64 keeps device-specific programs under `files/shaders`. Other scenes
can still compile new programs. Check the key format when updating GLideN64.

Android lowers game sound to 12.5% during microphone capture to limit speaker
bleed. Full volume returns as recognition starts. With `HYP_TRACE=1`, compare
`[audio] capture gain`, queue depth and `[glide] presentation gap` alongside
the recognition messages. Frame gaps of at least 50 ms are logged, including
initial shader compilation and intentional pauses.

## Device checks

On a Galaxy Tab S5e (SM-T720, Android 11), the stock Adreno 615 driver lacked
descriptor indexing. Turnip passed the probe and reached the title screen and
bedroom via Continue. Backgrounding and returning recreated the surface. The
title screen presented about 59 frames/s in SurfaceFlinger. This counts buffer
presentations, including repeated frames. It does not measure unique game frames.

To repeat the graphics check, use a save past the initial encounter. At the title
screen, get Pikachu's attention and say Thunder. Check for branching lightning
when the cheeks glow. An accepted word or a turning animation alone is insufficient.
Recorded Thunder and Thunderbolt clips were recognized with the test input path.
On the same tablet, removing Turnip from a test APK triggered the automatic
fallback to GLideN64 on Adreno 615 (ES 3.2). For GLES regression checks, verify
the bolts, gray stepping stones at the front door and moving ripples in Ochre
Fishing with a stationary camera. Repeat the attack after a restart to check
shader caching. Live microphone accuracy and external controllers still need
device testing.

## Automatic reports

After a crash, or when Android ends the game abnormally (memory, ANR, signal...), the launcher
shows the report on the next start and sends it once to the report inbox: the Cloudflare Worker in
`reports-worker/` (https://hyp-reports.pinball-leaderboard.workers.dev, deploy with
`npx wrangler deploy` there; admin key `HYP_REPORT_KEY` in `D:\AI\.env`). `python tools/fetch_reports.py`
saves waiting reports to `reports/` (gitignored) and marks them fetched; `--list` only shows them.

## Automatic updates

The launcher asks `https://hyp-reports.pinball-leaderboard.workers.dev/latest` on every start
(4 s timeout; offline = no check). If the published versionCode is newer it offers Update /
Not now; Update downloads `/apk/<versionCode>`, checks the SHA-256 and installs through
Android's PackageInstaller (the player confirms; the first time Android asks to allow
"Install unknown apps" for the game). Android only accepts an APK signed with the same key
(the Godot debug keystore every build uses). Publish a build after packaging with
`python tools/publish_android.py "what changed"` (bump versionCode in AndroidManifest.xml first).
