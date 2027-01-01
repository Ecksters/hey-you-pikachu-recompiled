# English N64 Voice Recognition Unit

[Game integration](../voice.md) · [Six-speaker tests](../testing.md) · [Physical VRU](hardware.md) · [Implementation map](implementation.md)

**Target hardware: US English VRU with the US game (NPGE).** The English VRU and Japanese VRS are [distinct, incompatible physical accessories](https://www.retro-gamer.de/wp-content/uploads/2024/11/RetroGamer_2025-1_Leseprobe.pdf#page=17). The shared controller type identifies a family of devices. It cannot establish language compatibility. The Japanese manual is a comparison source.

| Evidence | Use for the English target |
|---|---|
| US ROM and disassembly | Exact dictionary bytes, host-side initialization check, serialization and game policy. These describe what the US software expects. |
| [Physical English tests](hardware.md) | Measured mask behavior, capacity, idle, endpoint and cancellation tests on an original VRU through Raphnet. |
| US peripheral log | Device exchanges for the captured workload. Its 59 slots differ from the game's lists. |
| JP manual and JP log | Compare the common API and framing. Keep Shift-JIS, semisyllable limits, timeouts, gain and warning thresholds scoped to their source until tested on US hardware. |
| Emulator or project code | Reproduction choices. An implementation agreeing with itself cannot validate a hardware assumption. |

For English work start with [US records](records.md), [the US game routines](implementation.md) and [the bus evidence](joybus.md). See [English hardware experiments](experiments.md) for the remaining questions and how to answer them.

Start here when changing VRU behavior. This project converts an utterance plus the **currently registered US sound records** to a slot. The peripheral, the N64 library, the game and our keyword spotter each make different decisions. Keep those boundaries visible in code and bug reports.

| Question | Evidence and implementation |
|---|---|
| What does the Japanese manual document? | [SDK contract, state machine and Japanese input](sdk.md) |
| What actually crosses the controller cable? | [Joybus commands, framing, byte order and decoded captures](joybus.md) |
| What does an English word look like? | [US encoding, ROM layout, corrections and unknowns](records.md) |
| Which codes have evidence? | [361 sound indices](units.csv) and [43 NPGE dictionaries](sets.csv) |
| What does the current implementation approximate? | [Integration guide, failure cases and test plan](implementation.md) |
| How do I get the original material and reconstruct the data? | [Sources, local archive and build commands](sources.md) |

The [offline source archive](archive/README.md) includes the eight original raw Pastebins, protocol tables, SDK chapters, diagrams and function references.

## Follow a command through the system

1. **Host game.** The US game has 640 word rows. In dictionary 2, row 44 (“Thunderbolt”) occupies slot 52. In dictionary 0 the same row occupies slot 44. Those coincident numbers in dictionary 0 make a poor test of slot mapping.
2. **N64 software.** A game clears a dictionary, registers words in order, optionally masks entries and starts a listen. Sound patterns encode pronunciation. The microphone supplies sound to the peripheral. Neither the game's text labels nor a live transcript appear in the two wire logs.
3. **Transport.** Word uploads use command `0A`. Configuration writes use `0C`. Device identification (`00`), recognition state (`0B`) and ranked results (`09`) are distinct transactions. A helper in a recompiled game may intercept the library API above this transport.
4. **Recognition.** The hardware scores a limited vocabulary. Its internal templates, microphone processing and scoring function remain unknown. Our alternative translates the active records into approximate English phones and uses Zipformer keyword spotting. It returns one best slot or a miss.
5. **Response.** A hardware-style response can hold five ranked candidate pairs. The SDK exposes separate arrays of indices and distances. The game applies further acceptance rules. The local adapter synthesizes fields to satisfy that contract.

## Evidence conventions

**SDK** describes the published Japanese programming interface. **Capture** means observable bytes in the linked post-transaction logs. **ROM** means checked against a particular US revision. **Inference** means a proposed explanation, including community interpretations. **Project** describes software policy. These distinctions matter whenever the same term, status number or timing value appears at multiple layers.

The two logs contain **20,770 complete transactions**, 206 result packets, a reset marker and 14 unreadable packet markers. They are neither timestamped logic-analyzer waveforms nor paired microphone recordings. Separate [local experiments](hardware.md) use a physical English device and timestamped direct USB requests. A packet establishes what crossed the recorded interface, without proving why the device chose it.

## Guardrails for changes

- Preserve registration order, duplicate slots and raw words. Keep UI spelling, game row number, phoneme sequence and returned slot separate.
- Decode the region before interpreting the payload. The Japanese character rules and dictionary budget do not establish a US frame budget.
- Treat timeouts, no response, waiting, cancellation, poor matches and valid matches as separate cases.
- Keep the library independent of SDL, controller input, RDRAM and the game's HUD. Put transport, microphone lifetime, stale-result handling and game-specific policy in the host.
- Check the [known gaps](implementation.md) before broadening support. Update tests, evidence and provenance alongside any revised interpretation. Preserve unmodified sources separately from inferred repairs.
