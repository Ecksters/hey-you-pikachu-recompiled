# US sound records and the NPGE word table

Zoinkity's [English sound indices](https://pastebin.com/ajLzRLze) and [US word list](https://pastebin.com/JWwSVUS7) are the starting points. The link in the latter's fourth line leads to a **Japanese vocabulary**. Use the English index page for English codes. The local [rebuild](sources.md) preserves original line numbers, restores missing bytes from the cartridge image and generates searchable tables.

## Record grammar

An input record here is a sequence of **numeric 16-bit words**. A big-endian cartridge, a little-endian bus payload and a host-order C++ vector may all describe the same record. Convert once at the boundary.

| Word index | Meaning |
|---|---|
| 0 | Sum of the durations of the sound units |
| 1 | N, the number of sound units, excluding header and check |
| 2 through N+1 | Ordered sound indices |
| N+2 | Additive inverse of the preceding word sum modulo 65536 |
| N+3 | Zero in this game's stored strings. Exclude it from the library input. |

Require N + 3 words after removing the terminator. Verify the low 16 bits of their sum are zero. Never scan for a zero **byte**. Values such as 0300, F100 and F500 are legitimate complete halfwords. A general decoder should bound the read by available memory, validate N and find the terminator by length. The game's 64-halfword scan is a compatibility shortcut.

Example for game row 0, in host word notation:

```text
0012 0008 | 03A5 0024 0003 03CF 00A8 0003 0360 00EA | F356
```

The durations are 2 + 3 + 1 + 2 + 3 + 1 + 3 + 3 = 18. There are eight codes, not eight spoken phonemes. The unchecked part sums to 0CAA hex. Adding F356 gives 10000 hex. The library reads the sequence as `P IY1 K AH0 CH UW2` under its stress heuristic. Leading padding, the command and reserved field belong to the [wire envelope](joybus.md).

### Duration and pronunciation

[units.csv](units.csv) covers all **361** multiples of three from 0003 through 043B inclusive. Values are hex, other counts decimal. The original duration column agrees with this rule for every row.

| Inclusive code range, stride 3 | Frames per code |
|---|---:|
| 0003–0006 | 1 |
| 0009–0366 | 3 |
| 0369–03D8 | 2 |
| 03DB–0423 | 3 |
| 0426–043B | 1 |

Every ROM row and every English capture registration passes the duration and checksum tests. These are **recognition units**. No evidence here equates them with video frames, 10 ms acoustic steps, a frequency in hertz or one fixed interval of PCM. Multiples of three do not alone establish a ROM lookup stride inside the peripheral.

The source includes uncertain acoustic observations, alternatives and unresolved blanks. In the CSV `project_phone` records the current C++ approximation, `skip` consumes time without emitting a token, and `unknown` means the library has no rule. `has_note` indicates a source annotation, even if it is tentative. Usage counts include repeated game rows or repeated captured registrations. Look up the given line in the original, then inspect the actual neighbors in the local `unit-contexts.csv`. An example ID is a ROM table index.

- The 640 rows contain 5,160 occurrences of 228 distinct codes. The C++ ranges cover 271 codes, including skipped ones. All 228 game codes are covered. Mapping an unused code by interval gives no independent acoustic evidence.
- There are 129 source entries with a duration but no descriptive note. Four occur in NPGE. Their observed neighbors are below. The other 125 have no game example here. Do not invent missing syllables.
- The one-frame 0003 often precedes voiceless stops or an affricate. 0006 appears around voiced closures. Both can occur **within** a word. A literal word separator or fixed silence is an unverified interpretation. A 0003 in a payload has a different role from the registration command 0003.
- The one-frame indices 0426–043B precede particular vowel-like groups. For example, 0426 precedes 000C, 001B, 0024 or 0027, and 043B precedes 0210, 0213 or 0216 in the US game. The local context table enumerates every predecessor and successor for every observed code.
- The source suggests different constructions for the letter x at the start and inside words. Preserve multi-unit realizations. Do not make a character-to-code substitution table.
- The source notes equal or similar distances for several substitutions. Its tested clusters include 002A/002D/0030/0039/0045, 004B–0057, 005A/0069, 006C–0078, 0132–013E, 0162/0141 and 023A/023D/0240/0243/0255. Ranges here use stride three. Equal scores in one context do not establish universal interchangeability.

| Unannotated unit | Observed context in NPGE | Project interpretation | Confidence limit |
|---|---|---|---|
| 0012 | Row 7, 035D → 0012 → 00F9 | IY | One variant of the final syllable of Pikachu |
| 00F9 | Rows 6 and 7, after 0360 or 0012, before 00EA | Y | Possible glide, only two examples |
| 0147 | Row 594, 03D5 → 0147 → 0300 in cardboard-box | AA | One pre-rhotic context |
| 0183 | Row 201, 02E2 → 0183 → 0411 in play-what? | EY | One context at a word boundary |

The separate US capture uses 002A, 004B, 005A and 0423 outside current decoder families, respectively 10, 2, 5 and 20 times. **Only 22 out of 59** uploaded records contain entirely covered indices. The final twenty slots repeat a single-unit 0423 record. Its role could be padding or a deliberately chosen entry. Do not treat it as a proven silence token. A syntactically valid unknown record must retain its slot even when no keyword can be constructed.

### How the current decoder approximates phones

[us_phones.cpp](../../src/vru/zipformer/us_phones.cpp) checks record length, the additive check, nonzero stride-three membership, known family ranges and total duration. It collapses context-dependent indices, including several rhotic vowels, to one or more English tokens. It skips transition indices and assigns stress to the first eligible vowel. Preassigned AH0 is left unchanged. Later ER, IH and AH normally take 0, other later vowels 2. Exact assignments and overrides live in code and [the English profile](../../src/vru/zipformer/english). The code does not learn a speaker or rebuild the hardware's acoustic templates.

## ROM extraction and cross-check

Source image **NPGE revision 0**, native big-endian .z64. SHA-256 `9a255c6d36177283f1a72e3b2d57750b70f6c0f13c361fd60ae8545ab04aca43`. The [extractor](tools/build.py) checks this exact image before using fixed offsets. The following mapping applies to this loaded data region only.

| Structure | Guest address | ROM offset | Layout |
|---|---|---|---|
| Word table | 8010452C | 0AD6AC | 640 × 16 bytes. Four big-endian u32 fields for label pointer, record pointer, category and action. |
| Set table | 80106D2C | 0AFEAC | 43 × 8 bytes. Big-endian count followed by pointer to ordered u32 word IDs. |
| Example sound record | 80100680 | 0A9800 | Row 0, then zero halfword. |

Subtract 80056E80 hex from pointers in this region to get a ROM offset. All 640 names, records, categories and actions and all 2,053 registration positions agree with the local runtime catalog. All 640 IDs occur at least once. The word lists span 3–109 slots. Set titles in the recorder are descriptive labels supplied by the project. [sets.csv](sets.csv) gives counts and durations, including repeated rows, for each set.

| Identity | Count | Purpose |
|---|---:|---|
| Word-table row | 640 | Game-specific metadata |
| Distinct exact labels | 563 | Debug spelling, including numeric suffixes |
| Distinct complete records | 599 | Encoded acoustic patterns |
| Normalized prompts | 458 | Voice Lab scoring groups, lowercased with trailing digits removed |
| Distinct ordered lists | 43 | Available dictionaries in this game |
| Registered positions summed across lists | 2,053 | Pairs of dictionary and slot |

The shortest and longest records have 2 and 21 units. Frame totals range from 5 to 46. A game row is different from a unique phrase. Keep repeats even if the binary record or normalized prompt is identical. A game may distinguish slots at a finer granularity than the benchmark.

### Repairs to the US Pastebin

The US text has all 640 rows in ROM order. The first data line is 7. After removing presentation whitespace and decoding the quoted bytes, 637 records agree exactly. The other three are strict prefixes. Append these **bytes** to the end of the joined hex, then split on halfword boundaries. Do not repair just the four characters displayed as a checksum.

| Source line | Row | Label | ROM offset | Append hex | Correct ending in words |
|---|---:|---|---|---|---|
| 339 | 332 | pirate-sword2 | 0AB8C4 | 00 00 06 03 90 E7 C9 | 0126 0300 0006 0390 E7C9 |
| 467 | 460 | GASTLY | 0AC4DC | 00 | 02DF 0024 F100 |
| 476 | 469 | KRABBY | 0AC598 | 00 | 036F 0024 F500 |

Row 262 independently supplies the same complete GASTLY pattern as row 460. All restored records pass length, duration and additive checks. The cause of the damage is unknown. Original, restored and differing portions are separate columns in `repairs.csv`. The local `NPGE-corrected.tsv` contains all 640 complete records, in order, with no zero terminator.

### Regression examples

- Set 0 begins with eight Pikachu registrations, IDs 0–7. Row 5 contains just the latter five units of row 0. Rows 6 and 7 extend the last syllable differently. Row 382 also has the Pikachu label and appears at slot 30 of set 19. Numerical suffixes are label conventions, not counts encoded by the device.
- Row 45 (Thunder) is an exact six-unit prefix of row 44 (Thunderbolt). Row 43 (Thundershock) diverges after five units. Do not submit the short command as soon as its initial units match. Set 2 registers those three rows in order 43, 44, 45 at slots 51, 52, 53. Row 46 is a different Thunder pronunciation. There are additional variants elsewhere. Never hardcode these slots.
- Use set 42 to test small dictionaries. Use set 1 for the largest working set. Use a change of dictionary while processing a clip to test stale result rejection. The presence of a word in another set never licenses an out-of-list answer.
