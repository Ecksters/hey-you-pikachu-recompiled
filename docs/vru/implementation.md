# Implementation map for emulator and recomp work

The [current voice pipeline](../voice.md) combines the portable Zipformer library with an adapter for the recompiled game. The hardware bench and Voice Lab were developed separately. A functioning word picker only verifies the game-facing path.

## Which code owns what?

| Component | Responsibility | Useful entry points |
|---|---|---|
| [Public API](../../src/vru/zipformer/vru_kws.h) | Typed entries, indices and coverage | `Entry`, `Recognizer`, `Match` |
| [US interpreter](../../src/vru/zipformer/us_phones.cpp) | Validate and translate a host-order record | `us_phones` |
| [Recognition worker](../../src/vru/zipformer/vru_kws.cpp) | Active phoneme list, acoustic inference and fallback decisions | `build_keywords`, `recognize` |
| [Model preparation](../../tools/prepare_voice.py) | Verify model archive, prepare English variants | `prepare` |
| [Command test](../../src/vru/asr_test.cpp) and [record tests](../../src/vru/zipformer/test_records.cpp) | Replay a WAV against labels and check malformed records | `asr_test` and `test_records` |
| Host `src/vru/vru.cpp` | Intercept `osVoice*`, preserve order, manage pending outcomes, write guest fields | `ListenSession`, `submit_mic_result`, `osVoiceGetReadData_recomp` |
| Host `src/vru/vru_mic.cpp` | Device lifecycle, talk gating, voice feedback, worker and deadlines | `mic_listen_start`, `mic_talk_update`, `mic_voice_status`, `mic_listen_stop` |
| [Host adapter](../../src/vru/asr.cpp) | Adapt an ordered vector of records to the library | `hyp::asr::recognize` |
| Historical `src/vru/asr.cpp` | Upstream text recognition path | [Whisper baseline](https://github.com/RexTheLost/hey-you-pikachu-recompiled/blob/3550c7c187cc808f841e062f8c7479a4ba395250/src/vru/asr.cpp) |

A Joybus emulator must additionally implement routing, resets, partial transfers, byte order, checks, masks and status/result serialization. A recompile intercepting libultra calls should provide the ABI-visible behavior once. Avoid simulating a second packet transport through the same high-level hooks.

## Game-side code map for NPGE revision 0

Use [the host's reverse-engineering notes](https://github.com/RexTheLost/hey-you-pikachu-recompiled/blob/3550c7c187cc808f841e062f8c7479a4ba395250/NOTES.md) to locate functions. The names below describe inferred roles at virtual addresses. Compare with the original disassembly when the host substitutes a routine. In this revision the main executable mapping differs from the word-data mapping. The ROM checks below use actual file offsets.

| Guest location (hex) | Role |
|---|---|
| 80003FB8, 80003F30, 80004204 | High-level initialization, dictionary load driver and frame update |
| 80040DD4, 800404E8 | Probe type with mask 1F07 against 0100, initialize and check device ID. Connection state at 8009D530. |
| 80040608, 800406B4 | Clear and load dictionary in batches. Active set at 8009D534 and count at 800F8AD0. Avoid snapshotting a partially loaded set. |
| 8004090C, 800409CC, 80040BA0 | Start, poll and consume. The game stores status at 800F8AC4, ready flag at 800F8AD4, result at 800F8AD8 and handle at 800F8AF8. The wrapper's no-result sentinel FFFF differs from the SDK slot sentinel 7FFF. |
| 80040440, 80040C8C, 80040CF8, 80040D60 | Resolve a slot through the selected list, then fetch its name, category or action. |
| 80040E64, 800551C0 | Game mic mode and converter write. The local host's runtime gap implementation accepts converter calls without emulating an analog circuit. |
| 8004C8A0, 8004CDA4, 8004CAAC | Original initialization, dictionary clear and individual registration. |
| 80054BB0, 80054C70, 80055040 | Original start, result state machine and forced stop. |
| 80055630, 80055D70, 80055820 | Status query, result check and channel reset. |
| 80055910, 8005AAE0, 80055B40, 80055E20 | Read two, read 36, write four and write 20 data bytes respectively. Commands 0B, 09, 0C and 0A. |
| 800586A0, 8005B030, 80100390 | Address check, data check and PIF buffer. |

### Independent checks against the game

- The init routine calls the two-byte reader at 8004C9C0. It combines the bytes little-endian and stores the ID at 8009D990. The five converter settings at ROM 09E594 are **1E 6E 08 56 03**, matching the high bytes in both logs' initialization writes. The early ID query and the ordinary status query use the same transport in different phases.
- The start routine at 80054BB0 checks the mode and sends the four bytes 05 00 00 00. The implementation of GetReadData sets up 00 00 06 00 at 80054D6C–80054D78, writes it through 80055B40 and calls the 36-byte reader at 80054DE8. This confirms the direction of the operations independently of the command captions.
- The original GetReadData dispatches on **private mode** 1–4. It polls status, prepares retrieval, reads the result and can perform a final wait. A call can advance through several modes. The low three status bits are stored at handle +0C. In the initial status branch both 0 and 7 allow progress. Other observed states return 0C. Reads of the trailer's low bits and a saved status decide whether a final poll is needed. This differs from the recomp's shorter polling path.
- The load at 80054E18 reads a byte for the valid count. Candidate pairs become separate arrays, and at 80054F60–80054F70 the first slot is compared to 7FFF. The routine can force the count to zero. Preserve slot 0 as valid. A wrapper's ready flag and game-visible status 7 on success are not proof that the physical 0B poll returned 7.
- The game checks category 0D at 80012584–800125B8. It can advance to a later candidate subject to distance and rank checks. The adapter's one-answer path cannot reproduce every ranked outcome. The gameplay event exposes category, action, warning flags, level and duration. The threshold words at ROM 072EE4 and 072EE8 are 2000 and 200 decimal. The game augments flags for a weak level (0400) and excessive top distance (4000).
- The upstream notes call the first US word field a byte length. The complete data contradicts that interpretation. For row 0 it is 18 while the eight units occupy 16 bytes. The duration sum accounts for all 640 rows. See [record validation](records.md).

For measured mask semantics, capacity and a controller-emulator comparison, see [English hardware and Mupen64Plus](hardware.md). The original US mask routine begins at 8004CC5C.

## Slot and session invariants

1. Snapshot the dictionary when a job is accepted. Store the original binary records, each physical slot and any enable bits. Do not mutate a live session's list from a worker thread.
2. Generation changes on dictionary replacement or registration. A separate listen serial prevents the previous utterance being accepted on the **same** dictionary. The mic job ID keeps a timed-out computation from publishing into a later job. Each check protects a different transition.
3. A compact filtered list needs a reverse mapping to original indices. Masking a slot does not shift the game’s answer indices. Duplicate words can carry different actions. The project prefers the first identical keyword representation. This is a deterministic policy and can discard distinctions the hardware may hear.
4. Keep at most one pending answer for the current listen. Stop/cancel or a dictionary change must prevent a late submission. Never hold the mic lock while acquiring the VRU lock in the opposite order. Snapshot first and call outside the original lock.
5. Validate `0 <= index < registered_count` before using the answer. The library uses −1 to signal no match. A disabled or malformed record must not accidentally select slot 0. Keep unsupported slots in place without a keyword. Do not map a checksum failure to an unrestricted fallback vocabulary.

## What the Windows integration actually does

- The local initialization hook initializes the guest handle and writes the game-specific device identifier 1 at `8009D990`. This value is independent of the Joybus device-type representation. Guest addresses in this guide apply only to the checked NPGE build.
- Clear drops the dictionary and pending outcome. SetWord saves each record in registration order. A lookup by blob supplies human-readable names. The live list is authoritative even when it does not exactly match one of the catalog's 43 sets.
- Starting a listen sets the handle mode to 1 and status START. The game can listen before Z or the user can press Z first. A held button spans as many listens as the game requests. Only one result can satisfy a listen. Stop discards queued microphone results. Picker selections have their own synthetic button behavior.
- The desktop HLE keeps up to 300 ms of context before a press. The portable detector in `src/vru/speech_endpoint.h` takes 10 ms RMS frames. The normal gate is the larger of 0.003 and twice the running noise floor. A second gate uses the larger of 0.00016 and four times the floor. Four consecutive frames above either gate start BUSY. The continuation threshold is the larger of 80% of the lower gate and 4% of the peak frame RMS. If a Zipformer match fails, the worker may retry without quiet context from before the press. It keeps a successful first result.
- After 440 ms of quiet the HLE recognizes the word even with Z held. BUSY keeps the game polling while the worker finishes. On release during speech the desktop HLE allows up to 900 ms to finish capture. The recognition worker has a separate three-second deadline. A quiet hold keeps waiting. A very brief onset with under 80 ms of active frames can CANCEL and retry. Five seconds of ongoing speech triggers CANCEL and requires a quiet interval to rearm. These are software heuristics informed by the [US tests](experiments.md), not firmware constants.
- The poll hook returns `0C` while waiting. It can update the handle's status byte without returning a word. A pending result is delivered after at least 250 ms from listen start. A successful poll returns 0, clears the pending answer and resets the handle. Feedback belongs to the normal voice API. **Do not write the HUD's bubble size, patch game logic or hardcode a menu scene.**
- The local adapter synthesizes one candidate with warning 0, level 1000, relative value 40 and duration 800 ms. Accepted distance is `0100` hex. For explicit rejection the adapter uses slot 0 with distance 3000 decimal. Remaining slots and distances are `7FFF`. This deliberately depends on NPGE rejecting the distant candidate. An emulator should implement a genuine no-match response. The artificial value 40 would be below the SDK noise-warning threshold.
- The local game's `vruPoll` at `800409CC` examines feedback during polling. The host comments identify `voiceGetEvent` at `80012508` as checking level ≥ 200 and distance ≤ 2000. Validate the exact guest revision before porting those cutoffs. The SDK's fit-warning threshold is a different decision.
- Word checking, masking and gain calls currently have success stubs in the recomp. The capture logs and SDK explain future work, not proof of completed emulation. Japanese word registration, device electrical timing, ranked acoustic distances and real hardware gain response are outside the standalone library.

## Why keyword spotting behaves differently

The host supplies mono float PCM and only the registered records. The library uses an empty global keyword file and a fresh stream for each decode. It adds decoded patterns before English lexical alternatives. In this build the host supplies game labels with the records. Pronunciations can enrich **registered** entries only. See [voice setup](../voice.md).

- The base model uses one CPU inference thread, eight paths, 15 trailing blanks and default acoustic threshold 0.25. Individual pronunciation entries can override cutoffs. Flushing with 19,200 zero samples supplies decoder lookahead in memory. This does not add 1.2 seconds of waiting for the player.
- Coverage measures how many selected speech frames lie under the hit's adjusted timestamps. The best qualifying ordinary hit covers at least 50%. A short miss can get a second alignment with 80 ms of prepended zeros and a 60% requirement. An accepted ordinary hit takes priority.
- Levels are measured in 10 ms RMS windows. Very quiet input below 0.00015 peak frame is rejected. Below 0.0125, the implementation checks for quieter gaps and raises gain in powers of two, capped at 128×. This cannot restore clipped audio.
- A sufficiently periodic high-pitched miss can be retried at different speeds. The implementation estimates pitch from the utterance, with a 220 Hz threshold for the original speed retries. It tries 90%, conditionally 95%, then 80% above 300 Hz or 75% otherwise, then 98%. Strong or corroborated hits qualify. No age, gender or identity is passed to the recognizer.
- A remaining low-level miss can undergo two 200 Hz high-pass stages with pitch and activity measured again. The filtered path uses a stricter coverage criterion. Extra passes cost CPU on hard misses. Benchmark real latency separately from accuracy.
- The API reports a slot and coverage. A hit with coverage 0.9 is neither a 90% calibrated probability nor hardware distance 100. Do not invent a linear conversion. Hardware distances would need paired measurements from known utterances and slots.

The [adaptive retries and 140 ms provisional decode](../voice.md#pronunciation-and-timing) extend the original algorithm. Filtered pitch at or above 240 Hz makes additional pronunciation variants eligible. The final endpoint still uses 440 ms of quiet.

### Gopher64 as a comparison

[Gopher64's VRU](https://github.com/gopher64/gopher64/blob/main/src/device/controller/vru.rs) provides an independent example of assembling words, updating state and formatting replies. The examined version maps registered US sound strings to names, interprets Japanese character data and delegates selection to a user interface where available. It uses synthesized measurements and timed events. It is a useful protocol cross-check, not an original-hardware recording or a source of acoustic thresholds. Explicitly assemble wire bytes instead of depending on native-endian conversions. Do not inherit panic-on-unknown behavior, CRC-only dispatch or a fixed “talking” timer as hardware requirements.

## Tests to run when a change is proposed

| Scenario | Required observation |
|---|---|
| Same row in sets 0 and 2 | The returned slot changes with registration order. |
| Short/long prefix spoken on adjacent presses | “Thunder” cannot satisfy the following “Thunderbolt” request from stale state. Distinguish a fresh acoustic error from stale publication by logging IDs. |
| Press during silence, short noise, sustained speech, pause and release | Log handle status separately from the recognition result. A level meter alone does not prove a word was delivered. |
| Stop or replace the dictionary while a worker is busy | No old candidate reaches the next session. |
| Missing code, truncated payload, wrong checksum, masked first occurrence | Reject or omit that keyword without changing the indices of later words. |
| Force a slow worker, disconnect or return digital silence | Recover from timeout, permit another press and drop late work. |
| Compare two dictionaries with identical audio | Only enabled slots may be returned. A related but different active command counts as an unintended activation in an absent-word control. |
| Compare recognition engines | Freeze the runtime and pronunciations, use the same WAV and ordered dictionary, score the final saved take per speaker/prompt, and keep controls separate. |

Voice Lab is an offline test fixture. The separate family recorder buffers 400 ms on each side. That is a recording aid. It does not reproduce guest timing or the Japanese silence detector. Report development speakers separately from new speakers. Never check in personal speech, transcripts, local catalogs, ROMs, model binaries or generated per-record hints.
