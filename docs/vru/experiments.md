# English VRU hardware test plan

See [the English hardware measurements](hardware.md) for direct experiments and [the input harness](../../hardware/README.md) for reproduction. The following observations are from the US ROM under emulation with a physical English accessory. Console timing remains unverified.

## Speech bubbles with the game in control

We ran NPGE 1.0 with a private copy of the progressed save in Mupen64Plus 2.6.0 for Windows. A scripted controller provided Start and Z on port 1. Port 4 passed the game's Joybus requests through Raphnet socket 2. The 236 writes of 20 bytes each matched the expected 59 records of set 0 in order. We sampled the game's state without writing to it, and captured Rice frames. Host timing includes emulation, USB access and screen reads. Run suffixes identify local captures under `runtime/hardware`.

**Correct match while holding Z.** In run 053200-086303 the headset played one adult “Pikachu” with 200 ms of silence inserted at 510 ms in the original take. Times below are seconds from the scripted Z press. The measured DAC start was +0.437 s. The gap occupied roughly +0.781 to +0.981 s after trimming. The same generated stimulus was resampled for the recomp's SDL disk mic.

| Time | Observation |
|---:|---|
| 0.022 | Game starts listening. The initial device status is 1. |
| 0.586 | Device reports BUSY (5). The growing bubble starts at about 0.40. During the inserted gap the stored scale increases from about 0.45 to 0.49. No freeze or shrink. |
| 1.823 | Device reports 0. The game requests operation 6 and reads 09. Pikachu3 wins at distance 432. |
| 1.834 | Game status becomes 7. The stored growth scale had reached 0.656. The bubble leaves the microphone and shrinks in flight. Z remains down. |
| 1.845–1.865 | The game issues a short start and stop. |
| 2.476 | Another start. The game listens again without a second press. |
| 2.970 | The device reports BUSY again. No second clip played. The cause is unknown. |
| 3.691 | Z is released during BUSY. The game waits for the device. |
| 4.214 | A second 09 result arrives and the game sends a second bubble. |

**Cancellation is different.** In runs 052906-314264, 052946-273670 and 053018-959911 before repositioning the microphone, 5 changed to 3. The bubble burst in place, there was no 09, and the game stopped the listen on release. Run 053051-654866 had no playback but room and handling noise were uncontrolled. The device returned 1 → 5 → 3 → 5 → 3 during a single 6.5 s hold. CANCEL need not end a listen. After repositioning, the continuous clip (053127-400088) also produced a traveling bubble before release, even though the winner was “I choose you.” A send does not prove the intended word won.

**Game logic.** In NPGE, code starting at 80021D5C maps game status 5 to mode 1 and 3 to mode 2. Other statuses use mode 0. The routine starting at 80021F08 increases the mode 1 base scale by 0.2 times elapsed game time, capped at 0.8. The draw scale also has random variation. Never interpret the mode 0 reset to 1.0 as an inflated bubble. Read-only observation addresses are game status 800F8AC4, result flag 800F8AD4, SDK status byte 800F8B04, mode 800F01EC and scale 800F01F0. These addresses are specific to this game revision.

**Emulated comparisons.** With the same 3.7 s hold, the [Mupen core](https://github.com/mupen64plus/mupen64plus-core/blob/eb403312affbf1e17ad3338367e9a998b2dc90a0/src/device/controllers/vru_controller.c#L114-L139) took recorded BUSY intervals via port 4 bit 0020 and recorded result fields via the input plug-in. In 053307-029739 game status 7 appeared at +1.819 and +4.184 s. The first send and rearm reproduced closely. This tests core behavior with scripted input, not microphone detection. The SDK handle could still show 1 after a stop while hardware showed 0. Compare both layers before claiming parity.

In Zipformer recomp run 053339-143746 the same prepared clip yielded Pikachu6. The bubble kept growing to 0.8 by +2.58 s. Recognition started at Z release and the game got the result about 80 ms later. In separate controls digital silence produced no bubble (052529-243190), and a single word followed by a 6.5 s hold produced a pop at about 4.78 s (052455-917797). Native snapshots are about 96 ms apart. No game or HUD patch was used. These are timing studies, not independent accuracy trials.

### Automatic endpoint comparison

The new HLE accepted the 200 ms splice as one “Pikachu.” In title run 054644-315743 the log recorded delivery around +1.90 s and the next listen around +2.53 s. The physical comparison was +1.83 s and +2.48 s. The previous build delivered at +3.78 s. Each used a 3.7 s hold. Both software builds received the same prepared digital stimulus, verified by hash. The physical run includes the headset and microphone. The approximately 70 ms difference in this example includes the two capture paths, callback scheduling and recognition. It is not a general latency estimate.

- The streaming detector kept the 420 ms splice together and split 450 ms, matching the direct headset sweep. It also kept 430 ms and split 440 ms for this alignment. Synthetic state and timeout tests are in `tools/test_speech_endpoint.cpp` in the recomp workspace.
- In the initial endpoint build, releasing at +1.05 s during “Pikachu” still yielded a result at +1.93 s (054216-113730). In the final build, “Pikachu” and “Thunderbolt” were each sent once in one 5.8 s hold (054431-055486). Silence followed by “Thunder” at +5.5 s worked (054503-981950). A 60 ms pulse triggered a pop, then “Thunder” worked on the same listen (054538-828899).
- A separate synchronized input test fed the real mic capture code in 512-sample chunks and ran the compiled Zipformer worker with each final take's active dictionary. Of 544 final takes, the same 539 prompts matched as with direct full-file recognition. The adult scored 455/458, the six-year-old 32/33 and the eight-year-old 52/53. Reducing amplitude to 10% on the 99 shared speaker-prompt pairs yielded 87 correct, versus 85 with direct full-file input at that level. The quiet-context retry was developed on these clips. These regression checks are not a held-out performance estimate or a hardware accuracy comparison.

**Next tests.** Repeat in a gameplay scene, sweep the delay between two intended words, and measure false starts in quiet rooms and around sustained background noise. Include a larger group of speakers whose recordings were not used to develop the recognizer.

## First session with the original game

Use the English unit and its microphone. Use the US cartridge on a console for a video baseline, or run the original US game image through an emulator with direct controller access for the packet experiment. The console and PC sessions are separate. The Raphnet adapter can talk to the accessory from a PC. By itself it cannot listen in on the console's controller cable.

1. Record the unit's label including regional suffix, microphone model, adapter model and firmware, game revision, scene, save progress, controller mapping and capture method. Omit serial numbers. Keep microphone position and room noise consistent. Use a copy of the save past the initial interaction for the known main-menu Thunder test. Avoid changing the original save.
2. Start recording before power-on or emulator reset. Include a view of Z or an input overlay, the game display and the sound of the player. A separate room mic can serve as a timing reference. It does not capture the actual signal inside the VRU. At 60 fps a video frame represents about 16.7 ms. Clap once **before** initialization if separate recordings need alignment. Leave the room quiet during startup.
3. Establish a successful short command. Run the blocks below in order. Log actual speech and button times from the recording. Keep failed attempts and mark false starts. Three repetitions per condition are useful for diagnosis. A single pass is enough to validate the capture setup. Stop after the first block if the device or game never reaches a ready state.
4. Wait for the game to accept input again between trials unless the trial explicitly tests rapid reuse. Note scene changes and reloaded dictionaries. Verify the requested command is eligible in the current set before interpreting a miss.

| Block | What to do | Question answered |
|---|---|---|
| A. Baseline | Hold Z silently for 3 s and release. Repeat with “Thunder” starting about 0.5 s after pressing Z. Release immediately after the last sound. | Does silent input start a bubble, issue a stop or produce a result? What changes first on speech? |
| B. End of speech | Say the same word but keep holding Z for 0.2, 0.5, 1 and 2 s after the word. Include one trial holding until the game ends input, with a 12 s observation limit. | Does the device finish while Z is held? Does the game delay delivery? Does the bubble stop growing, disappear, pop or travel? |
| C. Within a command | Say “Thunderbolt” normally, then “Thunder … bolt” with approximate gaps of 0.2, 0.4 and 0.8 s. Keep Z down until 1 s after “bolt”. Include a natural “Use Thunderbolt”. | Does the first fragment trigger a final result? Is the longer command present at a lower rank? |
| D. Reuse | Give separate Z presses for “Thunder” then “Thunderbolt”. Reverse the order. Repeat each with the shortest accepted interval and with a 2 s gap. | Does the second cycle start, return a fresh result, get canceled or reuse a prior slot? |
| E. Cancellation | Tap Z with no speech, make a brief nonverbal sound, release midway through “Thunderbolt”, then speak normally in a fresh listen. | Can a rejected onset return to listening? Can a canceled result leak into the following listen? |

**Smallest useful return.** A single uninterrupted startup, silent hold, successful command, delayed release and two-command sequence, plus the scene and device details. A video alone establishes visible game behavior. A trace with no audio can establish packet ordering and registration contents. Pairing both resolves much more.

## Raphnet capture path

[Raphnet's Project64 raw input plug-in](https://github.com/raphnet/pj64raphnetraw) explicitly lists VRU support on compatible v3 and later N64 adapters and provides a ports 1 and 4 variant. [Mupen64Plus raw input](https://github.com/raphnet/mupen64plus-input-raphnetraw) is another direct-access route. Confirm the precise adapter, driver, plug-in and port assignment before collecting data. Use a controller on virtual port 1 and the physical VRU on virtual port 4. A single physical socket cannot take both plugs. If only one is available, verify separate input routing or use the PC-only harness plan below. Close any other program polling the adapter.

- Use direct access with the emulated VRU disabled. The current recompile replaces the library calls, so launching it normally cannot collect a physical-device trace. Check the mapped device by obtaining a real US word load and a changing result through the adapter.
- Capture at the emulator's PIF boundary immediately before and after each completed controller exchange. This needs logging support or instrumentation. The raw plug-in alone does not guarantee a trace file. Record the guest frame or cycle, host monotonic send and completion times, port, requested lengths, actual lengths, Tx, Rx, raw PIF flags, errors, reset and sequence number. Retain per-command order within a batched transfer. Record Z on the controller channel separately. Avoid extra status polls that could affect the transaction sequence.
- Record actual adapter timeouts, short replies and dropped frames. Do not replace them with zero bytes. USB round trips, emulator scheduling and batching limit timing precision. Host timestamps do not establish electrical timings. A genuine console bus capture would be needed to settle those.
- Preserve the raw trace and a session file together. Export complete VRU transactions only into a separate text view such as `03.03.0B0000.010097`, with an index back to the master rows. Lengths and payloads are hexadecimal. Keep failures and resets in the master. [trace.py](tools/trace.py) has reusable `packet`, `registration` and `result` helpers. Its whole-file decoder assumes the historical upload pattern. Add handling for masks, fragmented uploads and transport errors before using it on arbitrary logs.
- Keep private audio and captures outside Git. Use anonymous trial identifiers. Publish summaries or small consented traces only. No ROM, save or voice sample is needed in a public test report.

## Reading the first run

| Check | Record and compare |
|---|---|
| Startup | First identification, reset, 0B before the converter sequence and the next 0B after initialization. Compare cold power-on, soft reset and reconnect as separate conditions. Does the early word equal 0001 whenever NPGE accepts the unit? |
| Vocabulary | Count each 0C clear and size, group 0A blocks and match **the full ordered sequence** against [the 43 lists](sets.csv) using the generated slots and records. Preserve duplicates. Report multiple matching lists if they exist. A count of 59 alone identifies nothing. |
| Listening | Mark 0C start, every 0B raw word and low three bits, first and last audible speech, Z down and up, 0C stop, 0C argument 6 and 09 read. Retain repeated polls. Record the previous and next poll around each transition as an interval. |
| Game response | Onset, growth, pauses, pop, travel and accepted action each get a timestamp. Compare with status and button events. An on-screen change alone cannot prove a peripheral state. |
| Recognition | Keep all five slot/distance pairs, count, flags, level, relative strength, duration, trailer and CRC. Resolve indices against that cycle's load. Distinguish the device's first choice, intended command anywhere in valid ranks and the game's action. |

For a delayed release, a completed 09 while Z remains down supports an autonomous finish. A first result after release alone is ambiguous if the game stopped polling while Z was down. Test this independently with a host that keeps polling. If the result is fresh but the returned slot is “Thunder”, investigate recognition and endpointing. If the device returns “Thunderbolt” but the game acts on “Thunder”, inspect candidate selection and slot mapping. If no fresh read occurs, inspect cancellation and session state before tuning the model.

## Controlled follow-ups with the English accessory

These require a separate host that sends known-good commands through the adapter. Use the [Raphnet bench](../../hardware/README.md) and read the [completed experiments](hardware.md) before repeating them. Start by replaying the **host requests** from a good US session, honoring replies and readiness, with bounded retries and a stop on unexpected status. Keep polling cadence fixed and logged. Never replay saved replies as measurements. Verify the original command still succeeds between blocks. Vary one factor at a time.

| Priority | Experiment and controls | What would settle the question |
|---|---|---|
| 1 | Repeat the pause sweep without Z or the game. Deliver the same speech at a fixed distance from a speaker. Test short silence, sustained comfortable speech and continued silence after speech separately. | Bound onset, restart after cancellation, endpoint and maximum-listen time. Refine the transition with smaller steps. Compare with the JP values only afterwards. |
| 2 | Register 1, 2, 4 and 5 distinct known-good entries. Try a matching word, unrelated speech, room noise and silence. Repeat with duplicate words in different slots. | Determine when the device yields zero answers, a sentinel, valid count below five, a poor forced choice or no completion. Check tie order and unused pairs. |
| 3 | Keep the same list and recording. Swap “Thunder” and “Thunderbolt” slot order. Remove one, restore it, then disable it with a mask. Toggle slots 0, 7, 8 and the last slot. Compare odd and even mask lengths. | Separate vocabulary competition from fixed slot bias. Establish bit polarity, byte order, whether masks preserve indices and what happens to disabled candidates. Compare transmitted bytes with [the US mask routine](joybus.md). |
| 4 | Increase the number of known-good entries in small steps, first with shorter records and then with longer records at the same count. Start with real NPGE lists. Stay inside the host packet and count bounds. | Log the first rejected registration, status, total frames, total units and whether the valid prefix still works. Test any proposed budget on a new list. |
| 5 | Use the same utterance at several comfortable playback levels. Vary quiet versus background sound during startup separately from recognition. Record unchanged gain first. | Estimate the relationship of level, relative strength, distance and warning flags. Distinguish device warnings from the US game's additional 200 and 2000 comparisons. |
| 6 | Compare natural pronunciations, prefixes, variants and unrelated words with the same active list. Include “Pikachu”, “acorn” versus “corn”, and “boing-boing” only where registered. | Compare first-choice, any valid candidate, misses and false accepts with Zipformer. Recheck whether reported durations remain multiples of 16 ms. This does not establish the duration of a sound-record frame. |

## Trial worksheet and reporting

Use one row per attempt. Times are milliseconds on one monotonic clock relative to run start. Leave missing measurements empty. Link each trial to the complete packet rows using sequence numbers. Preserve repeated starts, multiple reads and canceled attempts in the full event log.

```csv
run,trial,scene,load,condition,intended,z_down_ms,speech_start_ms,speech_end_ms,z_up_ms,first_seq,last_seq,bubble_start_ms,bubble_outcome,bubble_end_ms,game_action,notes
```

For timing, report ranges, sample size, poll intervals and timeouts. For recognition, break down results by active set and prompt. Distinguish negative trials from omissions, adapter faults and ineligible commands. For a model comparison use the same predetermined final natural take per speaker and prompt across engines. Keep all repetitions of controlled timing sweeps as a separate experiment. Avoid tuning on the evaluation set. Document any speaker-to-mic playback mismatch.

An English unit can test the US game and English protocol. It cannot establish how Japanese hardware responds to the US startup probe, the internal DSP design, the exact acoustic features or the original scoring algorithm. Mark each future finding with its session, conditions and reproducible evidence.
