# Sources and reproducible reference data

These references serve different purposes. The linked SDK chapter describes the Japanese VRS application interface. Logs constrain byte-level behavior. The ROM establishes the US game's exact records. The pronunciation descriptions are observations or hypotheses. Implementation code explains the current project's choices.

## Reading list and original material

See [the original English hardware experiments](hardware.md) for independent physical tests and a pinned Mupen64Plus comparison. The [bench instructions](../../hardware/README.md) link the transport implementation from Raphnet.

| Source | Use and limitations |
|---|---|
| [Retro Gamer 2025/1, p. 17](https://www.retro-gamer.de/wp-content/uploads/2024/11/RetroGamer_2025-1_Leseprobe.pdf#page=17) | Hardware overview reporting incompatibility between the US and Japanese accessories. For the US compatibility check see the [actual game routine](joybus.md). |
| [Programming manual §26.8, original frameset](https://ultra64.ca/files/documentation/online-manuals/man/pro-man/pro26/index26.8.html) · [chapter body](https://ultra64.ca/files/documentation/online-manuals/man/pro-man/pro26/26-08.html) · [later rendering](https://ultra64.ca/files/documentation/online-manuals/man-v5-2/allman52/pro-man/pro26/26-08.htm) | Hardware, controller interaction, Japanese recognition, function descriptions, diagrams and precautions. The URL with “index” alone can look empty to text extraction. The body and 23 chapter images carry the information. |
| [Console Protocols, Voice Recognition Unit](https://sites.google.com/site/consoleprotocols/home/nintendo-joy-bus-documentation/n64-specific/voice-recognition-unit) | Controller-level observations, timing, gain examples, embedded tables and links to Zoinkity's work. Some captions are provisional. The nine embedded tables can be missed by text-only readers. |
| [ajLzRLze](https://pastebin.com/ajLzRLze) | English index table. 361 codes with duration and acoustic notes, including blank descriptions and end notes. Original spelling and uncertainty stay in the source file. |
| [JWwSVUS7](https://pastebin.com/JWwSVUS7) | 640 US rows and debug names. The header's kana link is the wrong decoding reference for English. Three repaired rows are documented in [US records](records.md). |
| [TcsfwpSM](https://pastebin.com/TcsfwpSM) | Early operational notes. Compare with the later description before implementing control semantics. |
| [6UiErk5h](https://pastebin.com/6UiErk5h) | Expanded packet, validation, region, registration, masking, control and result notes. Some pseudocode conflicts with the traces. |
| [5Fr9G36N](https://pastebin.com/5Fr9G36N) | US accessory test log. Its registrations differ from the game's US dictionary, even for a matching size. |
| [rNe7CQNf](https://pastebin.com/rNe7CQNf) | Japanese route log with annotated words, repeated load and bad-packet markers. |
| [kzMQBeTq](https://pastebin.com/kzMQBeTq) | Japanese Pikachu vocabulary, 597 rows, 572 distinct kana strings. Preserve duplicates and variants. The ordering is not a US-to-JP translation key. |
| [z7qbnviN](https://pastebin.com/z7qbnviN) | Japanese Densha vocabulary. 39 addressed entries with kana, romanizations and meanings, plus eight separate weather terms. The first captured registration order runs opposite to the listed address order. |
| [Gopher64 VRU implementation](https://github.com/gopher64/gopher64/blob/main/src/device/controller/vru.rs) | Comparison implementation for host code. Inspect the version being compared. It is independent of the SDK reference. |

All eight Pastebins above are attributed to Zoinkity by the Console Protocols page. The page links the English index twice. There are eight distinct documents. Source IDs double as local filenames. Additional leads include [Zoinkity's publication list](https://pastebin.com/u/Zoinkity), [Densha's VRS test menu](https://tcrf.net/Densha_de_GO!_64/en#VRS_Test) and the [historical HLE discussion](https://www.emutalk.net/threads/55279-Hey-You!-Pikachu-Possible-HLE-Implementation). These are leads for further research. They do not establish hardware semantics here.

### SDK function index

The individual pages are [Init](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceInit.html), [ClearDictionary](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceClearDictionary.html), [SetWord](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceSetWord.html), [CheckWord](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceCheckWord.html), [CountSyllables](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceCountSyllables.html), [MaskDictionary](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceMaskDictionary.html), [StartReadData](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceStartReadData.html), [GetReadData](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceGetReadData.html), [StopReadData](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceStopReadData.html) and [ControlGain](https://ultra64.ca/files/documentation/online-manuals/man/n64man/os/osVoiceControlGain.html). See also the [corrected count type](https://jrra.zone/n64/doc/n64man/os/osVoiceClearDictionary.htm).

## Rebuild from the library root

Python 3.10 or newer suffices for the verifier, downloader and extraction. Only the optional illustrated HTML reader requires Python-Markdown. Tests run entirely offline. The downloader requests the listed public sources only. It never sends the ROM, generated data or microphone recordings.

```powershell
python -B docs/vru/tools/test_reference.py
python -B docs/vru/tools/sources.py --manuals
python -B docs/vru/tools/build.py --rom "C:\path\to\your-own-NPGE.z64"
```

Add `--catalog runtime/catalog.json` to the last command to compare a local game catalog against the cartridge. If only the eight raw references are needed, omit `--manuals`. The local raw responses are under `runtime/vru-reference/sources`. If a host is unavailable, place the original raw .txt responses there without changing their line endings. The source tool verifies the eight SHA-256 digests in [sources.py](tools/sources.py). A different revision deserves review before changing the expected digests. It reuses cached files. Online mirrors may change independently. The chapter body is `sources/pro-man/pro26/26-08.html`. JavaScript-heavy pages and external navigation may still require the original site.

For the optional HTML reader, after building tables, run these commands in a Python environment with the Markdown package installed.

```powershell
python -m pip install "Markdown>=3.6,<4"
python -B docs/vru/tools/browse.py
```

Open `runtime/vru-reference/index.html` locally. The reader searches embedded tables without a server. Keep the surrounding directories for links to raw documents and CSV files.

### Generated files under runtime/vru-reference/derived

| Filename | Meaning |
|---|---|
| `NPGE-corrected.tsv` | Every ROM row and complete repaired US record, in game order |
| `words.csv` | Source line, debug label, scoring group, ROM offset, game metadata, record fields and set/slot associations |
| `repairs.csv` | Byte-level provenance for all three truncated US records |
| `slots.csv` and `sets.csv` | Every ordered registration and per-list size and duration summaries |
| `units.csv` | Complete code inventory, current mapping and evidence counts. Compare with the repository copy after editing the decoder. |
| `units-annotated.csv` and `unit-contexts.csv` | Original notes joined to each code and every observed predecessor/successor pair with game IDs |
| `US-events.csv` and `JP-events.csv` | Per-line Tx, Rx and decoded details, including opaque markers. The original source keeps all comments. |
| `US-registrations.csv` and `JP-registrations.csv` | Observed contiguous 0A groups only, with first source line and number of blocks |
| `US-results.csv` and `JP-results.csv` | Every result with raw prefix, five pairs, trailer and source line. Numeric fields use decimal. |
| `JP-kana.csv` | Every Japanese Pikachu line with Shift-JIS bytes in character order |
| `JP-train.csv` and `JP-load-2-reconstructed.csv` | Address-to-slot alignment and a separate reconstruction marking the single inferred entry |
| `summary.json` | Counts, warnings, gap positions and decoder coverage |

Use [build.py](tools/build.py) for exact-image extraction, [trace.py](tools/trace.py) for the **specific post-transaction format** and [test_reference.py](tools/test_reference.py) for offline vectors. The decoder validates the two known logs. A new capture with masks, interleaved writes, other opcodes or lost blocks needs a transport-aware assembler. Do not infer success from concatenating arbitrary adjacent writes.

The project tracks the guide, tools and two small derived summary tables. Original third-party materials, the full word catalog, per-line dumps and the HTML reader's output stay local under the ignored runtime directory. No recordings are needed to reproduce these tables. Do not package that directory with the voice model or commit it to a public repository.
