# Joybus framing and trace evidence

Read alongside the [Console Protocols VRU page](https://sites.google.com/site/consoleprotocols/home/nintendo-joy-bus-documentation/n64-specific/voice-recognition-unit), Zoinkity's [command notes](https://pastebin.com/TcsfwpSM) and [expanded communication notes](https://pastebin.com/6UiErk5h). The decisive examples below come from the [US log](https://pastebin.com/5Fr9G36N) and [Japanese log](https://pastebin.com/rNe7CQNf). Line numbers are one-based in the original raw files. [trace.py](tools/trace.py) verifies the bytes independently.

## Transaction boundaries

The console prepares PIF RAM, uses the Serial Interface (SI) to run a transaction and reads the result. The files show completed channel transactions in the form `txLength.rxLength.txBytes.rxBytes`. Lengths are **hexadecimal** and include the command byte in Tx. They are PIF bookkeeping, not an extra two bytes at the start of every payload. A standalone `FD` is a channel reset marker. It differs from a transmitted `FF` request. Log lines cannot be used as a clock. These sources supply no full electrical timing specification.

| Opcode | Tx/Rx hex | Request after opcode | Reply | Complete examples, US / JP |
|---|---|---|---|---:|
| FF | 01/03 | Reset and identify | Identification and status per Console Protocols | 0 / 0 |
| 00 | 01/03 | Identify | `00 01` plus one status byte | 15,151 / 3,202 |
| 01 | 01/04 requested | Standard controller input poll | The page reports silence from the accessory. Model a missing response at the bus boundary. | 0 / 0 |
| 09 | 03/25 | Packed address | 36 data bytes and CRC | 155 / 51 |
| 0A | 17/01 | Packed address and 20 data bytes | Data CRC | 236 / 87 |
| 0B | 03/03 | Packed address | Two status bytes and CRC | 548 / 339 |
| 0C | 07/01 | Packed address and four configuration bytes | Data CRC | 314 / 157 |
| 0D | 03/01 | Packed control and address check | One flag byte, zero in both logs | 525 / 5 |

The logs comprise 16,929 US and 3,841 Japanese complete transactions. The Japanese file also has one FD marker and 14 bad-packet markers. All packed address fields for 09–0C are zero here. That is a property of this sample. Validate the check bits before interpreting a nonzero address. The device's type bytes `00 01` correspond to numeric `0100` under the convention used by Gopher64. Do not reverse the status byte with them.

### Checks on the wire

- Split the big-endian address pair into the upper eleven bits and a five-bit check. Feed the eleven bits most significant first, then five zeros, through a five-bit register with feedback mask `15` hex. Start at zero. The result must equal the low five bits. This also holds for 0D.
- For the data CRC, process the **wire bytes** in order, starting at zero, with high-bit-first polynomial low byte `85` hex. XOR each input byte into the register and advance eight times. No final XOR in this formulation. Do not add extra zero bytes to this implementation.
- Check the 09 and 0B replies excluding their trailing check byte. For 0A and 0C, compare the reply against only the write data, excluding opcode and address. All 1,887 data checks and 530 control-address checks for 0D passed. A data CRC is separate from the US word's additive checksum.
- Never dispatch an operation from its CRC alone. The data bytes specify the operation. Distinct payloads can have the same CRC.

## Reset, identity and initialization

The Console Protocols author describes a roughly 1 ms low period, with driver uncertain, then approximate delays of 50 ms US or 0.5 ms JP. The expanded notes also mention waiting `0x23C346` Count ticks on US. These are observations and proposed software timing. No elapsed time is encoded in the supplied dumps.

1. Probe the channel and initialize controller state. JP line 1 records FD. US begins with status queries. The US log's line 4 contains an early 0B reply `01 00 97`. The US software notes propose a region check at this point. Neither the same probe in the same phase on JP nor an incompatible-device test is in these two files.
2. The 0D writes occur in order. The address-field pairs are `1E0C 6E07 080E 5618 030F`, representing data `0F0 370 040 2B0 018` after shifting away the five check bits. See US lines 5–9 and JP 3–7.
3. Both send 0C payload `00 00 01 00` and receive `97`. The following 0B data is `01 00` in US line 13 and `00 00` in JP line 11. Neither observation makes bit zero a universal region bit. It is also part of the recognition state.
4. Both clear the dictionary, check status, upload entries and poll. US sends `02 00 3B 00` (59 requested, CRC F9). JP sends `02 00 27 00` (39 requested, CRC 4F). The independent 52-word example on Console Protocols is `02 00 34 00` (CRC 35).

### English hardware compatibility check

US NPGE revision 0 independently confirms a software check. During initialization, after the wait and before converter setup, `8004C9C0` calls `80055910` (0B, address 0). At `8004C9C8–8004C9E4` the game forms `reply[0] | (reply[1] << 8)` and stores it at `8009D990`. The caller at `80040564–80040578` keeps the initialization return only if that **whole value equals 0001**. Otherwise it substitutes error 5. The US trace's early `01 00 97` supplies exactly that value followed by its CRC. The common `00 01` identification bytes belong to a different command.

This is a precise test for the US game at startup, not a permanent region register. The JP log omits the matching early probe. Its later zero does not establish what a Japanese accessory returns in the US sequence. During normal listening the low bits change. Keep this check separate from the runtime state machine.

**Identification status versus recognition state.** Info replies end in 00 or 01. US has 859 and 14,292 respectively, JP 448 and 2,754. Writes often precede 00 and a status read often precedes 01. Treat this as a handshake or readiness observation. A 01 suffix does not prove speech, a correct word or the completion of every initialization step.

### 0D control fields

The page splits the 11-bit payload into three high value bits and eight selector bits. Its proposed gain selectors are `C0` analog and `10` digital. The proposed value order is reversed within the three bits. Thus `98 13` packs selector C0, value bits 100 (interpreted 1) and check 13. `02 19` packs selector 10, value 000 and check 19. Confirm gain changes against hardware before relying on that convention.

The initialization selector/value-bit pairs are F0/000, 70/011, 40/000, B0/010 and 18/000. The US trace also repeats `0D 00 00` 310 times and `0D 08 0E` 211 times including initialization. The JP route contains only the five initial writes. Power control is one explanation. Pitch selection, gain autocalibration and a command to count matches have not been demonstrated by these traces.

## Uploads, masks and register writes

The payload after the two address bytes is a sequence of **little-endian halfwords**. Right-align each observed registration. Separate fixed envelope fields from the word. Leading all-zero packets are legitimate, including several in a row.

| Field order in decoded halfwords | English | Japanese |
|---|---|---|
| Zero padding | Fill to 80 bytes | Fill to 20 or 40 bytes |
| Command and reserved | 0003, 0000 | 0003, 0000 |
| Word | Frame sum, number of units, units, additive check | Shift-JIS character pairs interpreted as 16-bit values |
| Final word | 0000 | 0000 |

The two-byte reserved value is significant. Do not scan to the first zero to find the end. Decode each pair separately. Do not reverse the packet or a string. JP wire bytes `B5 82` correspond to Shift-JIS `82 B5`. A short Japanese word fits 14 character-data bytes in one block. The longer envelope accommodates up to 34. Actual short inputs in these logs end in `00 00`, even though a drawing in the expanded notes shows a different trailing pair.

For the US capture all 59 writes are **groups of four** consecutive 20-byte blocks. The byte-accurate offset for a record of length L, including the checksum but excluding the terminator, is `80 - 2 - L`. Put the command four bytes earlier. The 80-byte layout mathematically leaves room for at most 34 sound units. This is a packing bound, not a tested firmware limit. Resolve the expanded notes' unaligned pseudocode using the actual halfwords. The [US reference](records.md) gives the inner format.

### English upload and mask routines

The US cartridge includes both routines. These addresses describe **software sending behavior**. Only the word transfers have matching examples in the two historical logs. The [local English tests](hardware.md) exercise both.

- `8004CAAC` scans the supplied word in pairs up to the zero halfword. It clears 80 bytes, swaps each pair while copying the L nonterminator bytes into position, and stores the command byte 03 at offset `74 - L`. It calls the block writer at `8004CB8C/AC/CC/EC`, then polls at `8004CC04`. At `8004CC14–8004CC34`, status bit 0100 maps to return 0D and 0200 to 0E, in that priority order. The software branch is established even though the logs do not exercise both failures.
- `8004CC5C` takes a mask and byte length. It clears **40 bytes**, rounds the length up to even P, writes 04 at offset `38 - P`, leaves a reserved zero byte and copies the mask at `40 - P` in **original byte order**. The store at `8004CD24` uses offset 27 after the base advanced by two, one byte after the previous store at offset 28 (hex). Odd lengths receive a final zero byte at `8004CD30`. Supply padding explicitly. A set bit excludes that slot on the measured English device. For ten words with only 0, 7 and 9 enabled, the payload ends in `04 00 7E 01`.
- Two 20-byte transfers occur at `8004CD3C` and `8004CD60`. The normal path polls between them and after the second. The local 161-entry test confirmed both blocks, an intermediate 0080 status and a final 0000. The community notes propose a separate JP 20-byte stage. Its capacity cannot cover the entire nominal 255-entry range.

### 0C operations and 0B observations

Numbers in the first column are the **four data bytes after the address**. The next two columns are the corresponding decoded little-endian halfwords.

| Data | First | Second | Reply | Best-supported interpretation |
|---|---:|---:|---|---|
| 00 00 01 00 | 0 | 1 | 97 | Initialization |
| 02 00 NN 00 | 2 | NN | varies | Reset dictionary and declare NN entries |
| 05 00 00 00 | 5 | 0 | 4E | Begin a listen |
| 00 00 06 00 | 0 | 6 | 78 | Prepare a result for 09 |
| 00 00 07 00 | 0 | 7 | EF | Stop or cancel a listen |

**Resolving the contradictory labels.** In every one of 206 result reads, removing info and 0D traffic leaves a 0B status of 0 and a 0C argument of 6 immediately before 09. US line 433 sends 5, lines 435/454/534 observe 1/5/0, line 536 sends argument 6 and line 538 reads the result. JP lines 178/180/198 start in the same way. Line 241 sends 7, followed by status `0045` and then 0 at lines 243 and 246. In JP, 75 starts correspond to 51 result reads with 28 stop requests, so do not force a one-to-one mapping. Treat 6 as preparing a read, even if a note calls it “start.”

The low three bits of the status word match the SDK vocabulary. Preserve the rest. Reads are little-endian, so `45 00` is `0045` and `00 80` is `8000`. JP lines 991 and 1688 show the latter. The community software notes associate bit 6 with transient retry/error handling and high bits with registration errors, including `0100` for storage and `0200` for an invalid word. Those particular error paths need separate tests. Do not interpret a status word as an OSVoiceData warning.

The notes describe limited SI retries (up to four attempts in several paths), checking device type and presence, and a longer stop loop of up to 20 status checks. They also disagree about a predicate for stopping before reloading and about whether the counts include the original attempt. A robust implementation needs bounded retries, an explicit timeout and invalidation on disconnect. Repeated probes in a log alone cannot identify a retry policy.

## 09 response conversion

Offsets here are **hexadecimal, relative to the first reply byte**, excluding the two length fields and all Tx bytes. Check the whole result before committing it.

| Wire offset | Width | Decode | Guest destination |
|---|---:|---|---|
| 00 | 4 | Constant bytes `80 00 0F 00` throughout these logs. Preserve opaque. | None |
| 04 | 2 | Warning flags | 00 |
| 06 | 2 | Valid count | 02 |
| 08 | 2 | Level | 04 |
| 0A | 2 | Relative strength | 06 |
| 0C | 2 | Milliseconds | 08 |
| 0E + 4i | 2 | Slot for rank i, i = 0…4 | 0A + 2i |
| 10 + 4i | 2 | Distance for rank i | 14 + 2i |
| 22 | 2 | Trailer `40 00` in every example. NPGE reads the low three bits of the first byte as status. Interpretation of the remaining bits is uncertain. | Handle +0C, outside the result |
| 24 | 1 | CRC of bytes 00–23 | None |

The expanded notes place the CRC at 23. The trailer's second byte already occupies that position. **24 is the checksum offset**, as verified against every response.

The 16-bit count in this table is a convenient view of the two wire bytes. The NPGE routine takes **only byte 06** for the count, then clears it if the first slot is 7FFF. Byte 07 is zero in these captures. Its meaning on other hardware is unconfirmed. See the [game-side code map](implementation.md) for how the trailer and count are consumed.

For US line 538 the warning is zero, count 2, level 1437, relative 1916 and time 1200 ms. Pairs in rank order are (0,1143), (4,1228), (16,1273), (20,1283), (5,1298). Only the first two qualify. The trailer is 64 decimal and the CRC is 97 hex. JP line 316 gives count 1, slot 7 and distance 428. Slot 7 maps to the first JP upload's “proceed” entry.

| Observed quantity | US | JP |
|---|---:|---:|
| Results | 155 | 51 |
| Valid count histogram for 1, 2, 3, 4, 5 | 56, 41, 25, 14, 19 | 35, 11, 2, 1, 2 |
| Level range | 205–3322 | 158–3814 |
| Relative range | 584–31772 | 484–32767 |
| Time range, ms | 384–1552 | 368–1744 |
| Best distance | 240–1362 | 428–2048 |
| Warnings | None | Two weak, two strong, one poor fit |

All 206 responses have nondecreasing distances. Every reported duration is a multiple of **16 ms** across both logs. This suggests quantization of the duration field. It does not establish the time base of US sound indices, microphone sample rate or a host poll cadence. None of the responses has a zero valid count. Neither trace tests a dictionary smaller than five entries. Do not infer firmware behavior for those cases from the sample. For the US sentinel and additional warnings see the [game code](implementation.md). The [Japanese SDK](sdk.md) provides comparison values.

## Gaps and provenance

- The US file is labelled as a US test. It has 59 registrations but only 40 distinct bodies. Twenty consecutive registrations use the same single unit 0423. Only one complete body matches the NPGE catalog (row 282, “stop”). The other sounds are consistent with English train commands. Its title or registration count cannot establish the originating game. Do not merge it with NPGE dictionary 0.
- JP lines 13 and 3693 request 39 entries each. The first load exactly reverses the address order in [the Densha list](https://pastebin.com/z7qbnviN). The second has 38 decodable entries. Inserting the first load's slot 7, `しんこう`, at bad-packet marker 3729 uniquely restores the sequence. The first transfer is at line 49. **Inferred**, not recovered bytes. An independent source associates this entry with memory `801AF518` and ROM `84D58`. The separate eight weather terms are test-menu entries.
- Bad-packet marker 30 is in a status exchange following a complete upload. Only marker 3729 has this unambiguous word-order alignment. Preserve all 14 markers, including locations where the lost command cannot be identified. The [rebuild tool](sources.md) leaves raw logs intact and writes a separate inferred view.
- The [standalone experiments](hardware.md) cover pauses, BUSY abort, duplicate slots, masks and one-word dictionaries. A useful next step is synchronized controller, game, PIF and audio capture, including no match, ambient noise and gain conditions.
