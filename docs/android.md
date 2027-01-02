# Android port

The arm64 APK [compiles game functions on the device](runtime.md) and runs Zipformer offline. It tries RT64 with Vulkan
first and can fall back to GLideN64 with OpenGL ES 3.0 or newer.

## Build (Windows host, Git Bash)

Start with the [Windows build](../README.md#building-from-source), including the Release host tool in `build/win-Release`. Use JDK 21, Android SDK platform 35, build-tools 36.1.0, NDK 27.1.12297006, CMake, Ninja and Python. Set `JAVA_HOME`, `ANDROID_SDK` and `ANDROID_NDK` to the corresponding directories. Use forward slashes in Git Bash.

1. Unpack SDL 2.30.3 sources at `android/third_party/SDL2`. The test build used `ALooper_pollOnce` in place of `ALooper_pollAll` in `src/sensor/android/SDL_androidsensor.c` and the optional [AAudio diagnostics](../android/sdl2-aaudio-xrun-log.patch). Packaging applies the [USB receiver patch](../android/sdl2-hid-api34.patch) to a temporary copy of the Java sources.
2. Run `sh tools/build_android.sh Release` from the repository root.
3. Provide a signing keystore through `HYP_KEYSTORE` and its alias through `HYP_KEY_ALIAS`. Load `HYP_STORE_PASS` and, if different, `HYP_KEY_PASS` into the environment privately. Keep the key outside this checkout. A fork distributing independent builds should choose its own application ID in `tools/package_android.sh`.
4. Run `sh tools/package_android.sh`. It assembles and verifies `build/android/HeyYouPikachu.apk` using aapt2, javac, D8, zipalign and apksigner. For upgrades keep the key and increase the version code in the manifest.

The release app ID is `io.github.ecksters.heyyoupikachu`. It can coexist with the upstream app. The manifest omits network and package installation permissions. Diagnostics stay local and updates are manual.

## Touch controls

The overlay switches layouts when the game window, display density or safe area changes. It leaves the game picture at full size. Measurements use density-independent pixels (dp).

- **Side rails** appear on phones when each side of the centered 279 × 199 picture has at least 132 dp free after camera cutouts and mandatory system gestures. The left stick has a fixed center.
- **Thumb arc** appears on narrower phones and on tablet windows at least 600 dp tall in landscape. Touch the left half below the top controls and drag to move. The stick starts where your finger lands and returns to neutral when you lift.
- **Walking** uses the same stick in both layouts. The game sets speed from the largest change in vertical input. A gradual thumb roll can leave it walking slowly even at full travel. Touch input now stays neutral inside the walking dead zone, then starts with a large enough step to reach normal speed and blends back into the original range by 60 of 85 units. Hold **Look** for unmodified fine vertical aiming. Physical gamepads keep their existing response.
- **Talk** sends Z until the finger that started the press lifts. Sliding across A or B keeps Talk active. Sliding onto Talk from another control cannot start a recording. Another finger can move the stick or press a button. Lift Talk before opening Words or the extra controls.
- **Word feedback** appears next to Talk for 1.5 seconds, then fades. A repeated word starts a fresh timer. If you hide the controls, feedback appears at the bottom center. The label never captures touches. See [response times on the S5e](voice.md#android-talk-release).
- **C** supports a directional press or drag. Hold left or right to step sideways, press up to face Pikachu or press down to toggle looking around. Hold **Look** (R) while moving the stick for temporary look mode where supported.
- **•••** opens the D-pad, L, R, clock, battery and **Hide controls**. Tap **Show** to restore the overlay. The hidden setting persists. **Words** still opens the current vocabulary.

To test the layout and pointer handling on the host with JDK 21, run these commands from the repository root.

```sh
src=android/src/com/hyprecomp/pikachu
javac --release 11 -d build/touch-test "$src/HypNative.java" "$src/TouchControls.java" android/tests/TouchControlsTest.java
java -cp build/touch-test com.hyprecomp.pikachu.TouchControlsTest
```

## How it fits together

- `android/src/com/hyprecomp/pikachu/`
  - `LauncherActivity`: first start only: pick the ROM (Android file picker, copied to
    `files/baserom.us.z64`; the game validates it, keeps `files/data/hyp.n64.us.1.0.z64` and
    deletes the copy, a wrong file is deleted too so the next start asks again), unpack the
    bundled speech assets to files/data/models/zipformer and ask for microphone permission.
    The Words picker remains available without permission.
  - `HypActivity`: SDL's activity (loads `c++_shared`, `SDL2`, `main`) + the controls overlay.
  - `ControlsView` draws the overlay and microphone feedback. `TouchControls` handles
    layout and pointer ownership. `HypNative` sends buttons and stick values through
    JNI (`src/android/android_glue.cpp`).
  - Words: a list of the words the game listens for right now (grouped); tapping one says it.
- Native: `program_dir()` is the app's files dir; graphics are set to 2x N64 resolution, 4:3,
  no MSAA, high-precision framebuffer off (menu.cpp's non-Windows `attach`). Zipformer uses one thread per inference and can [schedule retries concurrently](voice.md).
- Back gesture is trapped (it would close the game); leave with Home.
- Background: SDL's APP_WILLENTERBACKGROUND pauses the runtime (patch N64ModernRuntime/0003:
  no VI/AI events, game clock shifted by the paused time) and the audio; on return RT64
  rebuilds its Vulkan surface from SDL's new ANativeWindow (patch rt64/0003). If Android
  kills the process in the background, the game still starts over (no save states).
- Full screen: the game activity lays out under the system bars and camera cutout.
  On Android and Windows, RT64 patch 0009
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

The game temporarily stores compressed scenery in the depth buffer's memory.
GLideN64 can mirror a queued depth clear into that memory even when framebuffer
copying is disabled. The [Android host](../android/gliden64/host.cpp) keeps
those clears on the GPU. Otherwise a clear during decompression can corrupt
both the textures and the drawing commands that follow them.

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

To check the scenery fix, use GLideN64 and enter the front yard, return to the
bedroom, then take the sliding door to **Ochre Fishing Hole**. Repeat the load
because the failure depends on timing. Check for natural ground colors, intact
trees, reflections and moving water. Check logcat for `UNKNOWN GBI COMMAND`
errors, especially `0x62` and `0x72`.

On the Android 11 S5e, the corrected GLideN64 build passed that route and a
direct visit from the bedroom. During 10.05 seconds of fishing, a diagnostic
build counted 590 game updates and 589 buffer swaps. The Android 9 S5e also
loaded the existing save after an in-place update. The pond's performance on
Android 9 still needs a separate measurement.
