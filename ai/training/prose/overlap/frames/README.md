# Exchanging one word inside two identical surroundings

Can an observation about a position outside the shared wording distinguish two
words that both fit locally? This [experiment](plan.md) starts with two genuine
paragraphs from different articles. Exchange a central word while preserving the
same two, three, four or five positions **on both sides**. At each radius k the
local sequences of length 2k+1 are unchanged in aggregate. Each assignment has
the same local evidence. This holds however many times a local sequence was
seen.

Take an outside Mass on the left or right. The
[paper's matrix](../../../../symbols.md) can tell us whether that Mass and a
proposed central word occurred at their required displacement. Now use the
central word and its nearest neighbor on that side as one Collection. Require
both at their specified positions relative to that **same occurrence** of the
outside Mass. Repeat with another shared neighbor, through all k. At distance
k+1, attaching every neighbor gives contiguous evidence. At distances 8 and 16
we leave positions free even at full depth.

Each placement contributes one point per side if witnessed, regardless of how
many times. Compare the two placements taken together before and after exchange.
Each entry below gives **original wins / ties / exchange wins**. The two
assignments can tie at any score, including zero.

## When both local choices already occurred in training

Require both intact local sequences observed, and all tested Masses alphabetic.
These are the `supported` rows in the [development counts](results/dev.txt). The
original words can be retrieved more often as the Collection grows, especially
near the surrounding wording.

| Shared on each side | Outside distance | Trials |  Signed endpoints |       Add nearest |           Add two |       Add three |
| ------------------: | ---------------: | -----: | ----------------: | ----------------: | ----------------: | --------------: |
|                   2 |                3 |  2,331 | 730 / 1,461 / 140 | 1,236 / 947 / 148 | 1,424 / 752 / 155 |                 |
|                   2 |                8 |  1,961 | 350 / 1,446 / 165 | 600 / 1,052 / 309 |   697 / 899 / 365 |                 |
|                   2 |               16 |  2,004 | 359 / 1,442 / 203 | 620 / 1,088 / 296 |   673 / 943 / 388 |                 |
|                   3 |                4 |    845 |    129 / 674 / 42 |    278 / 494 / 73 |    337 / 430 / 78 |  368 / 404 / 73 |
|                   3 |                8 |    841 |    108 / 685 / 48 |   222 / 510 / 109 |   263 / 448 / 130 | 288 / 421 / 132 |
|                   3 |               16 |    915 |     84 / 764 / 67 |   209 / 567 / 139 |   255 / 487 / 173 | 246 / 481 / 188 |

Consider the first row. Even if all four signed placements and all four
extensions by one neighbor were witnessed under **both** assignments, adding a
second neighbor gave 152 / 292 / 24 across 468 trials. This makes a new
distinction on evidence already saturated at the preceding level. At distance 16
the same restriction gave 112 / 233 / 79. Repeating at radius three and distance
16 gave 55 / 173 / 41 with two neighbors but 55 / 150 / 64 with three. The last
extension there favored the exchange more often. The larger Collection can also
lose useful observations.

Some of the same questions reappear at different distances. The alphabetic
requirement includes the two external origins at that distance, so trial counts
can change. Compare columns within a row. The full data include controls using
the left side alone, the right side alone, opposite signs, either sign and a
subset with no article reused per radius. Across all trials with two shared
neighbors at distance 3 and all triple conditions met by both assignments,
adding one more neighbor gave 928 / 1,911 / 271. At distance 16 it gave 755 /
1,841 / 559.

## One distinction and one mistake

The [example script](examples.py) displays the first qualifying original win and
exchange win at each depth where all conditions at the preceding depth hold.
These shortened selections from the
[Wikipedia corpus](../../../corpus/links/README.md) are case-folded, spaced and
bracketed for comparison under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The links
credit each article's contributors. The second link on each line identifies the
source revision.

- [The Wonderful World of Puss 'n Boots](https://en.wikipedia.org/wiki/The_Wonderful_World_of_Puss_%27n_Boots)
  ([revision](https://en.wikipedia.org/w/index.php?oldid=1351425259)) reads
  `it a key [example] of the japanese`.
- [Dictionary of American English](https://en.wikipedia.org/wiki/Dictionary_of_American_English)
  ([revision](https://en.wikipedia.org/w/index.php?oldid=1336055279)) reads
  `been a key [member] of the project`.

Both `a key example of the` and `a key member of the` occur in training. The
central words have witnesses with the outside Masses under both assignments.
Attach the nearest shared word on each side. The original retains all four
observations, and the exchange loses one on the left and one on the right. The
outside facts change the answer.

- [Sir Archibald White, 4th Baronet](https://en.wikipedia.org/wiki/Sir_Archibald_White,_4th_Baronet)
  ([revision](https://en.wikipedia.org/w/index.php?oldid=1341517456)) reads
  `september … he was [then] moved to … the`.
- [Cheng Tzu-tsai](https://en.wikipedia.org/wiki/Cheng_Tzu-tsai)
  ([revision](https://en.wikipedia.org/w/index.php?oldid=1350668532)) reads
  `health … he was [later] moved to … applied`.

At distance eight, attaching the nearest shared word leaves four observations
for the exchange and three for the original. Attaching the second leaves three
for each. Both central words can plausibly occupy these positions. This test
cannot separate Meaning from topical repetition, grammar, proper names or
habitual wording. It measures whether evidence outside the local sequence points
toward the original placement. Both openings and their following words are
available to the test.

## Reproduction

Use the shared development streams, [paragraph checks](../README.md) and sealed
one-site literal widths. Add `--pilot` to the four run, audit and report
commands to use the small copy.

```bash
sha256sum --quiet -c ai/training/prose/overlap/frames/before.sha256
python3 -m unittest ai.training.prose.overlap.frames.test_frames
python3 -m ai.training.prose.overlap.frames.run dev
sha256sum --quiet -c ai/training/prose/overlap/frames/results/dev.sha256
python3 -m ai.training.prose.overlap.frames.audit dev
python3 -m ai.training.prose.overlap.frames.audit dev --literal
python3 -m ai.training.prose.overlap.frames.report dev --literal
python3 -m ai.training.prose.overlap.frames.examples dev
```

The [selection](select.cpp) and [training scan](observe.cpp) took seven minutes
on one CPU, with peak resident size below one GiB. The [audit](audit.py)
reconstructed 828,216 queries, checked 2,755,487 positive training witnesses
directly and checked all 138,036 contiguous decisions with independent widths. A
complete pilot replay checked the first occurrences and absences as well. The
[digests](results/dev.sha256) cover the fixed sample, queries and witness
positions under `tmp/symbols/prose/overlap/frames/dev/`.
