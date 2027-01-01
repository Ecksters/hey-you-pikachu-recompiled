# VRU source archive

These files accompany the [VRU research guide](../README.md). Start with the [source notes](../sources.md) for provenance, limitations and known transcription errors. The snapshots preserve the material used in the analysis, including mistakes. Consult the [physical English tests](../hardware.md) before applying Japanese SDK behavior to an English accessory.

## Protocol research and vocabulary

Console Protocols credits Zoinkity for the eight Pastebins. These are byte-for-byte copies of the raw responses, including original line endings and duplicate entries. The Console Protocols article includes all nine embedded tables inline.

| Offline copy | Original |
|---|---|
| [Console Protocols · Voice Recognition Unit](console-protocols.md) | [voice-recognition-unit](https://sites.google.com/site/consoleprotocols/home/nintendo-joy-bus-documentation/n64-specific/voice-recognition-unit) |
| [English sound indices](ajLzRLze.txt) | [ajLzRLze](https://pastebin.com/ajLzRLze) |
| [US game word list](JWwSVUS7.txt) | [JWwSVUS7](https://pastebin.com/JWwSVUS7) |
| [Early VRU notes](TcsfwpSM.txt) | [TcsfwpSM](https://pastebin.com/TcsfwpSM) |
| [Expanded protocol notes](6UiErk5h.txt) | [6UiErk5h](https://pastebin.com/6UiErk5h) |
| [US accessory trace](5Fr9G36N.txt) | [5Fr9G36N](https://pastebin.com/5Fr9G36N) |
| [Japanese accessory trace](rNe7CQNf.txt) | [rNe7CQNf](https://pastebin.com/rNe7CQNf) |
| [Japanese Pikachu vocabulary](kzMQBeTq.txt) | [kzMQBeTq](https://pastebin.com/kzMQBeTq) |
| [Densha vocabulary](z7qbnviN.txt) | [z7qbnviN](https://pastebin.com/z7qbnviN) |

## Nintendo 64 SDK · Japanese VRS

| Offline copy | Original |
|---|---|
| [Nintendo 64 programming manual §26.8](vrs.md) | [26-08.html](https://ultra64.ca/files/documentation/online-manuals/man/pro-man/pro26/26-08.html) |
| [Nintendo 64 programming manual §26.8 · v5.2](vrs-v52.md) | [26-08.htm](https://ultra64.ca/files/documentation/online-manuals/man-v5-2/allman52/pro-man/pro26/26-08.htm) |
| [osVoiceInit](osVoiceInit.md) | [osVoiceInit.html](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceInit.html) |
| [osVoiceClearDictionary](osVoiceClearDictionary.md) | [osVoiceClearDictionary.html](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceClearDictionary.html) |
| [osVoiceSetWord](osVoiceSetWord.md) | [osVoiceSetWord.html](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceSetWord.html) |
| [osVoiceCheckWord](osVoiceCheckWord.md) | [osVoiceCheckWord.html](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceCheckWord.html) |
| [osVoiceCountSyllables](osVoiceCountSyllables.md) | [osVoiceCountSyllables.html](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceCountSyllables.html) |
| [osVoiceMaskDictionary](osVoiceMaskDictionary.md) | [osVoiceMaskDictionary.html](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceMaskDictionary.html) |
| [osVoiceStartReadData](osVoiceStartReadData.md) | [osVoiceStartReadData.html](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceStartReadData.html) |
| [osVoiceGetReadData](osVoiceGetReadData.md) | [osVoiceGetReadData.html](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceGetReadData.html) |
| [osVoiceStopReadData](osVoiceStopReadData.md) | [osVoiceStopReadData.html](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceStopReadData.html) |
| [osVoiceControlGain](osVoiceControlGain.md) | [osVoiceControlGain.html](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceControlGain.html) |
| [osVoiceClearDictionary · 1999 revision](osVoiceClearDictionary-1999.md) | [osVoiceClearDictionary.htm](https://jrra.zone/n64/doc/n64man/os/osVoiceClearDictionary.htm) |

The [original frameset](https://ultra64.ca/files/documentation/online-manuals/man/pro-man/pro26/index26.8.html) wraps the first chapter. Each edition uses 23 [local figures](figures/). Four images differ in v5.2 and have a `v52-` prefix. The function pages share the corresponding original tables. Compare the two ClearDictionary signatures before relying on the earlier count type.

## Preservation and verification

The pages are static reading copies. Site navigation, scripts, tracking, frames and decorative images are omitted. Links within the collection point to the local documents. Original URLs and further reading remain available for comparison. The pages and figures retain their original authorship and notices, including Nintendo’s confidentiality and copyright notices. The project's license does not cover third-party material.

From the repository root run `python -B docs/vru/tools/sources.py` to verify the eight pinned responses and every archived document and figure against [SHA256SUMS](SHA256SUMS). See [build instructions](../sources.md) to generate a browser edition with local links. The archive itself needs no ROM, account or network.
