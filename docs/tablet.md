# Galaxy Tab S5e renderer and voice tests

SM-T720, Android 11, Adreno 615. These observations predate the merged release candidate and cover commits `be3bd42` and `b635a40`. Both offline builds use the private test package `com.hyprecomp.pikachu.prtest` and replace each other in place. They include the same native game library and require the player's ROM. The GLES variant forces GLideN64. Auto used RT64 with Turnip on this tablet.

## Graphics checks

- With Turnip omitted in a diagnostic build, the stock driver failed RT64 setup with result 4 and the game automatically started GLideN64 on OpenGL ES 3.2. Backgrounding and resuming reattached EGL and resumed audio.
- The Thunder recording shows the second spoken command after getting attention on the title screen. Look for the bright central strike and the branching arcs.
- [The front yard](images/gate.png) shows gray stepping stones.
- We measured [Ochre pond](images/fishing.png) on video. During the stationary view, two water patches moved by a median of roughly one and two pixels per 200 ms sample while the bank stayed fixed.
- The motion checks used local tablet screen recordings. The yard and pond were captured before the final shader warmup and audio changes.

## Voice and timing checks

The original Android mix faded to silence during Talk. GLideN64 also compiled shaders on the graphics thread during attacks. For example, two compilations took 129 and 123 ms around a 262 ms gap between presentations. The new build seeds 19 shader keys on first use and leaves the generated binaries in local storage.

Using an empty shader cache, replay two Thunder WAVs, select Thunder, replay a Thunderbolt WAV, select Thunderbolt, then hold Talk for 1.25 seconds without speaking. The diagnostic APK used the same native library as both offline APKs.

| Test | S5e observation |
| --- | --- |
| GLideN64 recorded prompts | All three reached the game. Inference took 310, 310 and 350 ms on a worker. |
| Word picker | Both selections reached the game. |
| Live Talk | Volume dropped to 12.5% and returned to full. No word accepted on the quiet test. |
| All six actions | No presentation gap of 50 ms or more and no empty audio queue during these actions. The longest logged gap between audio submissions was 36 ms with 15,424 bytes still queued. |
| Restart with cache | Two Thunder recordings recognized in 330 and 300 ms. No presentation gaps of 50 ms or more during the commands. |
| RT64 with Turnip | Both recorded prompts reached the game in the automatic build. No empty audio queue during the commands. |

The audio queue was sometimes empty during startup. Other scenes can still need new shaders. The timing tests measure the game and SDL queue. They do not measure sound at the physical speaker or establish live recognition accuracy in a noisy room.
