# Japanese VRS manual and API comparison

**Scope.** This chapter documents the Japanese accessory. Every SDK limit, state description, gain value and timing below belongs to that reference unless independent US evidence is cited. Use the [English code map](implementation.md) for the US ABI and the [capture comparison](joybus.md) for observed wire behavior. In particular, do not set an English endpoint timer to 400 ms or enforce a 10-second cutoff from this manual alone.

The [programming manual, §26.8](https://ultra64.ca/files/documentation/online-manuals/man/pro-man/pro26/26-08.html) describes a Japanese VRS. Its first sections cover hardware, capabilities and software flow. The [later manual](https://ultra64.ca/files/documentation/online-manuals/man-v5-2/allman52/pro-man/pro26/26-08.htm) helps interpret broken characters and types in the earlier HTML. For packet fields use [Joybus](joybus.md). For English input use [US records](records.md).

## Physical and recognition model

The [N64 hardware index](https://nindb.net/nintendo-64/hardware/index.html) identifies the recognition unit as **NUS-020** and the microphone as **NUS-021**. The US game's usual connection is controller port 4, zero-based channel 3. A general host should honor the requested channel and device queries instead of making every port report a voice unit. These accessory family numbers do not establish regional compatibility. The Japanese VRS and English VRU have different recognition hardware variants and word formats.

A dedicated microphone plugs into the recognition unit. The unit occupies an N64 controller port and draws power from the console. A hand controller can occupy a different port. Detection and classification happen in the accessory model. The host sends a working vocabulary and receives ranked indices and measurements. The game can bind a button to listening, but Z itself has no dedicated VRU command.

The published system recognizes a single utterance without prior training by the player. Its Japanese model uses semisyllable features. The documented limits are about 10 seconds of input before excess sound is treated as noise, about 0.4 seconds of quiet for endpointing and up to five ranked answers. Those numbers describe different operations. They give no conversion between English record frames and seconds. The 0.4-second interval does not specify microphone pre-roll or the behavior of a speech bubble.

## One recognition cycle

1. Initialize SI and the message queue that receives `OS_EVENT_SI`. Query attached controllers with `osContStartQuery` and `osContGetQuery`. Check the per-port error, then compare the masked type with `CONT_TYPE_VOICE`. Pass the zero-based channel (0–3) to initialization. Keep a handle per device and serialize its transactions.
2. Load the intended number of entries. Each successful registration gets the next zero-based index. Preserve different pronunciations of one command as different slots. Apply an optional availability mask after registration.
3. Start listening, indicate when input is possible and poll for the result. The manual allows polling once per game frame. Observe `cmd_status` on pending calls. A caller can react to voice onset well before an answer exists.
4. When a result arrives, check the valid count, warning flags, candidate range and quality. The game owns the decision to retry or act. If there is no candidate, never dispatch slot zero by default. Begin a fresh listen for the next utterance. To change dictionaries while active, stop recognition before clearing.
5. Restrict the active vocabulary when possible. Short similar words increase ambiguity. Breathing, coughing and environmental sound can trigger recognition. The manual recommends gating input and delaying the speak cue until the device is ready. See [the example and precautions](https://ultra64.ca/files/documentation/online-manuals/man/pro-man/pro26/26-08.html#07).

### Library entry points

All return a signed status with 0 indicating success, except the void syllable counter. Names below match the API. The examples describe contracts, not C definitions for linking.

| Call | Inputs and effect | Details to preserve |
|---|---|---|
| `osVoiceInit` | SI queue, handle, channel | Initializes both control state and device. Do this before device operations. |
| `osVoiceClearDictionary` | Handle and unsigned 8-bit requested count | 1–255. Resets dictionary registration. The old page's `us` type is a typo. [Correct declaration](https://jrra.zone/n64/doc/n64man/os/osVoiceClearDictionary.htm). |
| `osVoiceSetWord` | Handle and pointer to one word | Pointer interpretation depends on region. A failed registration must not consume a successful slot. |
| `osVoiceCheckWord` | Japanese word pointer | Software validation of registerable input. Has no handle. Use before user-defined registrations. |
| `osVoiceCountSyllables` | Japanese word and output pointer to a 32-bit count | Measures semisyllables. Account separately for the per-entry overhead. |
| `osVoiceMaskDictionary` | Handle, mask bytes and byte length | Changes eligibility without moving entries. All words start enabled. |
| `osVoiceStartReadData` | Handle | Arms recognition with the current registrations. An ordinary count mismatch is invalid. |
| `osVoiceGetReadData` | Handle and output structure | May return pending several times, updating status. Read result fields only when valid. |
| `osVoiceStopReadData` | Handle | Interrupts an active recognition cycle. Invalidate outstanding work for that cycle. |
| `osVoiceControlGain` | Handle and two signed gain selectors | Analog 0 or 1 and digital 0–7. Both default to 0. Out-of-range arguments are invalid. |

The [word-registration page](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceSetWord.html) describes a specific exception to the count check. If registration exhausts dictionary storage, the successfully loaded prefix can still be recognized. Retain its actual length. This differs from stopping early without an overflow. The manual's plural `osVoiceSetWords` in an error example refers to the singular routine.

### State lives in the handle

For the N64's 32-bit ABI the handle has a queue pointer at `+00`, channel at `+04`, private signed mode at `+08` and one byte of command status at `+0C`. Do not serialize the layout of a desktop struct with a 64-bit pointer. The application reads the status. The library owns the other fields.

| Status | Meaning | What may happen next |
|---|---|---|
| 0 READY | Idle or processing complete | Start a new cycle, or retrieve an already completed result if this cycle has one. |
| 1 START | Listening without confirmed voice | Continue polling. |
| 3 CANCEL | A short input was discarded | Still receptive. This differs from an explicit stop request. |
| 5 BUSY | Voice detected or recognition underway | Continue polling. A noise burst can go to CANCEL. |
| 7 END | Finishing, results becoming available | Retrieval can complete here. The manual describes a very brief transition back to READY. |

Do not require every poller to observe every state. The two logs include 1, 3 and 5, but neither shows low bits 7 on a status read. Status 0 alone does not tell whether there has ever been a listen. A successful info reply's third byte, the command-status byte, the private handle mode and a function return value are separate fields.

### Result memory

The [result contract](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceGetReadData.html) comprises fifteen 16-bit values, 30 bytes total. Use the guest's byte order and memory helpers. The device packet has a different layout.

| Guest offset (hex) | Field | Interpretation |
|---|---|---|
| 00 | `warning` | Bitmask. Several warnings can coexist. |
| 02 | `answer_num` | Number of valid leading entries, 0 through 5. |
| 04 | `voice_level` | Input strength in device units. |
| 06 | `voice_sn` | Strength relative to background. No established dB conversion. |
| 08 | `voice_time` | Duration in milliseconds. |
| 0A–12 | `answer[0..4]` | Five slot indices. `7FFF` means unavailable. Zero is a real slot. |
| 14–1C | `distance[0..4]` | Five distances, smaller is better. These offsets denote the starts of halfwords. |

A physical response can fill all five pairs while validating only the first one or two. Preserve the other pairs when emulating a trace. Bound any lookup by the actual dictionary size, mask and valid count. A distance is neither a probability nor Zipformer's coverage score.

### Warnings and failures

| Warning | SDK condition | Evidence and caution |
|---|---|---|
| 0400 TOO_SMALL | 100 < level < 150 | JP lines 606 and 3573 carry this flag at levels 158 and 252. The published interval alone cannot reproduce the log. |
| 0800 TOO_LARGE | Level > 3500 | JP lines 1753 and 3074 have levels 3606 and 3814. |
| 4000 NOT_FIT | Best distance above 1600 in the table | The prose includes equality. JP line 2157 has one valid result at distance 2048 and the flag. Exactly 1600 remains a boundary to test. |
| 8000 TOO_NOISY | Relative level ≤ 400 | No positive sample here. Do not deduce this bit from the JP status value `8000`. |

An advisory warning can accompany success. The game may choose to tolerate it. The reference says high sound levels at startup can raise the detection threshold. Analog selector 1 attenuates by 3 dB. Each digital step attenuates by 0.4 dB up to 2.8 dB. These gains are distinct from host microphone gain, software normalization and voice thresholds.

| Return category | Appropriate response |
|---|---|
| `CONT_ERR_NOT_READY` | Keep polling an existing listen. Preserve the previous result buffer unless the ABI requires an update. |
| `CONT_ERR_NO_CONTROLLER`, `CONT_ERR_DEVICE` | Re-query presence and type. Do not retry word registration on a different accessory. |
| `CONT_ERR_CONTRFAIL`, `CONT_ERR_VOICE_NO_RESPONSE` | Transport or device failure. Separate bounded retry and recovery from pending recognition. Older HTML sometimes spells the first prefix `CONT_ERRO`. |
| `CONT_ERR_INVALID` | Check order, counts, channel and arguments. |
| `CONT_ERR_VOICE_WORD` | Reject an invalid word, correct it and register again. |
| `CONT_ERR_VOICE_MEMORY` | Stop adding entries. Track the successful prefix or rebuild a smaller set. |

The recomp's local constant named `CONT_ERR_VOICE_NO_RESPONSE` carries `0C` on the pending path. For this game that is a retry, semantically `NOT_READY`. Preserve observed numeric behavior. Verify the exact version's SDK header before reusing the symbol in a general emulator.

## Japanese registration details

Use Shift-JIS, not the bytes of a UTF-8 or UTF-16 host string. The SDK constrains a word to 17 characters and a set to 880 semisyllables, including one overhead unit per entry. For typical five-syllable entries this gives 880 / (10 + 1) = 80. The separate 255-entry limit still applies.

The [SDK tables](https://ultra64.ca/files/documentation/online-manuals/man/pro-man/pro26/26-08.html#06.3) store kana in GIFs. A plain-text scraper loses them. See `t26-08-01.gif` for the code chart, `02.1–7` and `03.1–7` for restrictions and `04` for the caution list. The [later rendering](https://ultra64.ca/files/documentation/online-manuals/man-v5-2/allman52/pro-man/pro26/26-08.htm) resolves the missing long-vowel mark and identifies small tsu.

- The encoding chart covers the long mark `815B`, full-width hiragana `829F–82F1` and katakana `8340–8396` with the Shift-JIS hole at `837F`. Membership alone is insufficient. Do not accept arbitrary kanji, punctuation or half-width input.
- The long mark, syllabic nasal, gemination mark and small wa cannot lead. The chart also restricts small ka and ke at the start. Small tsu cannot end a word. A nasal or small tsu cannot immediately precede the long mark. Repeated syllabic nasals, even across scripts, are disallowed.
- Small vowels and contracted sounds depend on their predecessor. Representative romanized predecessor classes are **fu/vu** for small a, **u/te/de/fu/vu** for small i, **to/do/fu/vu** for small u, **u/shi/ji/chi/di/tsu/fu/vu** for small e and **u/fu/vu** for small o. Small ya/yu/yo follow eligible i-row consonants or vu. Use the images for the exact script-specific exceptions. A phonetic romanization can conflate kana.
- Table 4 row 6 lists characters forbidden **after** small tsu. One community description reverses the direction. The SDK caution image also warns about initial small tsu or nasal and invalid followers even if a validation call fails to catch them.
- In the counting model, an initial standalone vowel costs two half units and a later one costs one. A nasal, lengthener or gemination mark costs one. Consonant-vowel and contracted forms generally cost two, with extra cost for certain medial k/t/c/p onsets without preceding small tsu. Verify ambiguous combinations against the region's software counter. The English timing field is a different encoding.

**Japanese manual only.** The [physical US unit](hardware.md) uses the opposite mask polarity. The published example operates by bit. For slot `i` test `(mask[i >> 3] >> (i & 7)) & 1`, with 1 enabled. For ten words, enabling only slots 0, 7 and 9 yields bytes `81 02` before transport packing. Use ceil(count/8) bytes and clear unused high bits. The [mask page](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceMaskDictionary.html) has an inconsistent prose sentence about one byte per word. Its worked bit numbering and final-byte padding resolve that inconsistency.
