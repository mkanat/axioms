# Additional tests with hidden rules and changed Entity numbers

We generated 12 synthetic universes. Each appears twice, first with the numbers
used to construct it and again after randomly renumbering all the Entities. The
renumbering preserves every pair's rank, including any noise. A method that
benefits from the original numbering can lose that advantage on the second file.
The two files for a universe are paired measurements. There are 12 distinct
sources of ranks in these 24 tests.

Each file contains all 293,761 ranks of 767 Entities. We used the SR01 format
with 16 available ranks. The ten-byte header and two entries per byte take
146,891 bytes. Each file is a separate compression task. The reader cannot
assume access to the other numbering.

A separate contributor prepared the inputs without reading the compressor under
test. During development only numbered binary files were placed in the shared
workspace. The [generator](generate.cpp), [key](key.csv) and
[digests](sha256.txt) were withheld until the search was frozen.

## Generation rules

Number the Entities from 0 to 766. Let $a<b$ denote their **original** numbers
and $d=b-a$. Values below are ranks minus one. Take the remainder after division
by 16 for arithmetic outputs outside 0 through 15, except where clipping is
specified. Integer division discards the remainder. For the cases using regions,
the region number is the quotient of the Entity number divided by 128 and the
block number is its quotient on division by 32.

| Case          | Rule                                                                                                                                                                                                                                                                                                        |
| ------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| quartic       | $3a^2 b^2 + 5(a+b) + 7d^2 + 11$                                                                                                                                                                                                                                                                             |
| nested        | Split at 289 and 561. Within the three parts, use sum, bitwise exclusive OR and gap, respectively. Between parts one and two use 12, between one and three use $d+4$, and between two and three use 9.                                                                                                      |
| band          | Use $d/2$ for gaps through 31, the sum for gaps 32 through 167 and $a/17+b/17$ thereafter.                                                                                                                                                                                                                  |
| period        | Start with $5a+3b+1$. Where $a+2b$ leaves remainder 4 on division by 31, substitute the bitwise exclusive OR. Where $3a+b$ leaves remainder 7 on division by 107, substitute 15. Where $a+b$ leaves remainder 11 on division by 59, substitute the gap. Each later substitution overrides the earlier ones. |
| grid          | Assign integer coordinates inside each of six rectangular regions. Add absolute differences in the two coordinates, divide by 33 and cap at 15.                                                                                                                                                             |
| network       | Link consecutive Entities. Add random links within blocks, within regions and across the whole list. Count links on a shortest path, subtract one and cap at 15.                                                                                                                                            |
| topics        | Assign sets of topics, with eight draws from a region's eight topics and seven from all 64. Discard duplicates. Divide intersection size by union size, multiply by 15, round to nearest with halves up and subtract from 15.                                                                               |
| votes         | Generate 24 synthetic binary votes with probabilities depending on the region and issue. A vote is missing with probability 7%. Count disagreements, giving half for an issue with either vote missing. Round the sum down and cap at 15.                                                                   |
| hierarchy     | Between regions use 10 plus the difference in region numbers. Between blocks within a region use 6 plus the difference in block numbers. Within a block use the highest differing bit position, numbering the rightmost bit zero.                                                                           |
| heterogeneous | Between regions use twice the topic value plus the voting value, divided by three. Within odd regions use the grid rule. Within even regions assign one random four-bit number per Entity. Use the absolute difference of the numbers within blocks and their sum between blocks.                           |
| contaminated  | Split at 427. Use the sum between parts and the gap within each. With probability 3% replace an entry by a uniformly chosen different value.                                                                                                                                                                |
| uniform       | Choose each entry independently from 0 through 15 with a pseudorandom generator.                                                                                                                                                                                                                            |

The mixed case draws its own features. It shares no input file with the
individual topic, voting or grid cases. The arithmetic, grouped and noisy
examples were chosen to exercise distinct behaviors. They do not estimate the
frequencies of such behaviors in observed data.

## Reproduction

Use Bash and a C++20 compiler from the repository root.

```sh
d=ai/inference/experiments/functional/integrated/holdout
out=$(mktemp -d)
g++ -O3 -Wall -Wextra -std=c++20 "$d/generate.cpp" -o "$out/generate"
"$out/generate" "$out/files" > "$out/key.csv"
diff "$d/key.csv" "$out/key.csv"
sha256sum "$d/generate.cpp" "$d/key.csv"
(cd "$out/files" && sha256sum -c -) < "$d/sha256.txt"
```

The study used the files in `tmp/fc-holdout/`. To populate that directory,
replace `"$out/files"` with `tmp/fc-holdout` in the two commands above.

The generator checks the rank range, file length and padding, then reopens each
file, inverts the numbering and verifies all ranks. A separate run with GCC's
undefined behavior sanitizer reproduced the same key and all 24 byte streams. We
recorded the following SHA-256 digests before evaluation.

| File         | SHA-256                                                            |
| ------------ | ------------------------------------------------------------------ |
| generate.cpp | `69b48a37940c3c9a18778deef3f9bd381d3d7b4c1dc638ecbca78bfb54bc1302` |
| key.csv      | `395381d1e38ed36b0d9b6fa517fed6ca3b0d0ebb5dfe7117037835ae2b48c30a` |
