# How well does the game understand a command?

**671 of 683 final recordings matched the intended command.** Two resolved to a different call and ten returned no word. Six people recorded the prompts in their own voices. The automated replay scored the first result against the word list assigned to each recording.

This is a development benchmark. We used all six voices to improve the system. A player in a different room, speaking into a different microphone, can get different results. The recordings and speaker profiles stay private.

## Same recordings, four configurations

| Speaker | Takes | Whisper base.en | Parakeet Redux | Earlier Zipformer | Adaptive Zipformer |
|---|---:|---:|---:|---:|---:|
| Adult male | 458 | 423 | 422 | 455 | **455** |
| Adult female | 53 | 52 | 51 | 50 | **51** |
| Age 4 | 33 | 25 | 20 | 13 | **31** |
| Age 6 | 33 | 30 | 27 | 32 | **32** |
| Age 8 | 53 | 50 | 44 | 52 | **52** |
| Age 10 | 53 | 49 | 50 | 49 | **50** |
| **All** | **683** | **629 (92.1%)** | **614 (89.9%)** | **651 (95.3%)** | **671 (98.2%)** |

Each speaker contributed **one final take per prompt**. Earlier retries, including experiments with unnatural pronunciations, were excluded. The adult male covered the full 458-prompt catalog. The other sessions concentrated on common commands. Each take counts equally, giving the longest session more weight. Four children together scored **165/172**. The two adults scored **506/511**.

We first froze Zipformer after working with the adult male and the six- and eight-year-olds. The three later sessions had extra audio around the button press. On these 139 new takes the frozen build scored 112, Whisper 126 and Redux 121. The adaptive build reached 132 after tuning on those speakers. Across all six speakers, it recovered 20 misses while retaining every previously correct Zipformer match. The largest gain was 18 commands for the youngest speaker. Whisper still led by one on the adult female session.

## What it missed

| Speaker | Rejected commands | Wrong command |
|---|---|---|
| Adult male | `pi-kakapi-` | `pikka` and `pika` both returned `pi-ka` |
| Adult female | Alakazam, Eevee | — |
| Age 4 | You're so cute, Terrific | — |
| Age 6 | Great job | — |
| Age 8 | Hey! | — |
| Age 10 | Hey!, Bring that here, Alakazam | — |

The recognizer only sees registered slots. We group numbered variants that refer to the same prompt, while distinct calls keep separate labels. The [per-command CSV](command-results.csv) gives the check counts, correct results, substitutions and false activations for all 458 prompts. Subtract correct and wrong from checks to recover the number of rejections.

## Changing the active vocabulary

We reused each recording with other game dictionaries containing its target. We also deliberately tested lists where the target was absent. Any returned command counted as a false activation in that test. These are repeated checks on the same recordings. Keep them separate from the 683 primary takes.

| Speaker | Correct in other eligible lists | Wrong word | Rejected | False activations with target absent |
|---|---:|---:|---:|---:|
| Adult male | 1,143/1,193 | 36 | 14 | 3/458 |
| Adult female | 486/493 | 0 | 7 | 3/106 |
| Age 4 | 361/406 | 1 | 44 | 2/66 |
| Age 6 | 379/406 | 0 | 27 | 0/66 |
| Age 8 | 471/493 | 0 | 22 | 1/106 |
| Age 10 | 476/493 | 0 | 17 | 3/106 |
| **All** | **3,316/3,484** | **37** | **131** | **12/908** |

Eight false activations came from 683 primary controls and four from 225 additional controls. These were also present before adaptation. This measures confusion between familiar commands. Testing unrelated speech and household sounds would require separate recordings.

## From recording to gameplay

- **Windows microphone timing.** The streaming worker and RC2 made identical decisions on all 683 final takes and 683 out-of-list controls. Both recognized 670 intended commands, including 30/33 for the youngest speaker. The Windows replay included 300 ms of silent pre-roll and a simulated release. Whole-file replay scored 671/683. See [release timings and earlier experiments](voice.md#windows-timing).
- **Original accessory.** We also replayed 33 common prompts from three speakers twice through an English VRU. Room playback and the original microphone changed the signal significantly. The [paired hardware tests](vru/hardware.md#paired-replay-of-33-shared-commands) include processed audio controls, transport checks and repeatability. A direct comparison of clean digital WAVs with the physical microphone would confound recognition and playback quality.
- **Android.** [Galaxy Tab S5e results](tablet.md) cover an earlier build, including recorded commands during graphics and audio measurements. The on-device compilation APK was checked separately on an Android 14 emulator with ARM translation. It imported the US game file, ran the title screen and opened Words after compilation. Live speech on the merged APK still needs a physical-device check.

For a repeatable check with public example clips, follow the [Windows test procedure](voice.md#building-and-checking). The [research archive](../hardware/COMPARISON.md) describes how the full private replay was structured.
