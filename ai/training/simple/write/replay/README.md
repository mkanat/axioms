# Can we reproduce the positions and the words?

This is a second implementation of the [paired writer](../design.md), built from
the decision rules and the [paired text](../../../corpus/simple/plan.md). It
shares no writer code, token tables or trained index with the first
implementation. The two implementations use the same corpus and rules, so
agreement can check the calculation but cannot validate those choices.

## What the replay does

[Collection](collect.py) reads the original rows and assigns integers to
case-folded Masses in order of first encounter. The [writer](ballots.cpp) learns
from all 6,986,565 cuts of the same-title training pairs. A cut comes before the
first word, between two words or after the last word. Each evaluation starts
with the whole ordinary introduction and the Simple words visible through that
cut.

Call the number of words consumed at the last alignment $a$ in the source and
$b$ in Simple, the matching width $w$ and the current prefix length $n$. After
each visible word, compute the length of the common ending at **every** source
position. Keep one row of this table. If no ending matches, retain the previous
alignment. Otherwise choose the longest match. For ties, prefer the endpoint
closest to $a+n-b$, then closest to $n$, then earliest.

Sort the training cuts three ways. One order compares the entire visible Simple
text backwards through Start. Two more compare up to eight words on each side of
the opening. The left side reads Simple backwards from $n$ and the right side
reads ordinary English forwards from $a$. Alternate the two sides, trying each
side first in its own order. Pad with Start and End. Both orders first
distinguish the empty opening, uninterrupted agreement from Start, and other
openings by $\min(6,n-b)$.

In either paired order, narrow the sorted range one column at a time. Keep the
deepest match with at least one word from each side and at least three different
training articles. All matching cuts vote, even if several come from one
article. We also reconstruct the Simple-first ballot requiring just one article.
Ties go to the earliest contributing training article and cut.

A training vote may give its actual next word or indicate a source position. Use
displacement zero for a direct copy. Otherwise take the first displacement from
1 through 64 with two consecutive matching positions, allowing End as the
second. Without a match use the literal next word. End itself always votes
literally. Project a winning displacement into the current source. A position
exactly at the end gives End. A position past it has no projection.

The [selected rule](../calibration.md) requires both paired orders to give
strict majorities and their projections to agree. Otherwise the writer uses the
unpaired choice. Its Simple vote is the plurality at the longest matching Simple
suffix. Copy the source at $a+n-b$ through End if the prefix has agreed from
Start or the Simple vote is unavailable. After a fresh match ($b=n$ and $w>0$)
also copy if $w+1$ reaches the Simple match width or the proposed word occurs
among that suffix's next words. In the remaining cases take the Simple vote.

To write more positions, extend the opening with the writer's own answer,
realign and ask again. Methods that have generated identical prefixes share the
next lookup. Once they write different words, each branch continues on its own
text. The writer finishes all replies before the [auditor](audit.py) opens the
first implementation's records.

## Two additional comparisons

Keep the same agreement rule as the [other interventions](../interventions.md).
At each agreement the Simple-first voters who supported the winning marked vote
have actual next words too. **How well would their most frequent word do?** Use
that word in `concur_mode`, resolving ties by the same earliest occurrence rule.
Compare both the next word and all six real positions.

For a second check, restrict attention to agreements where the Simple-first vote
moved ahead by a positive displacement. Keep only projections that occurred
**zero times as a literal next word in either group of matching cuts**. The
`both_novel` row compares the projection with the most common actual next word
across the whole Simple-first group. This tests a local absence. That word can
occur elsewhere in training or in the supplied article. The result can include
End.

## Checks and scoring

The replay checks the vocabulary, order of questions, last alignments, Simple
suffix width and vote counts, first contributing cuts and all fields of both
Simple-first ballots. It checks 20 next-position columns, including the aliases
for the selected choices, ten complete six-position replies per question and
four free replies at each available cut of 0, 4 or 8. The last check covers the
words and stop reason through 36 positions. It also checks the common score
rows, including how many articles gained or lost correct answers.

During development we corrected two details in the replay. After a stale
alignment, plain copying advances by $n-b$ and gives End even past the source. A
proposed displacement past End still fails. We initially pooled empty and
nonempty openings. The checks cover both, while the comparisons below follow the
main score tables and count **nonempty** openings only. Six real positions
require six remaining words. The separate `through` comparison allows an earlier
End.

Each comparison reports **wins / losses** for the position-based writer. A win
means only that writer was exact. A loss means only its rival was exact. Both
writers can miss after giving different answers. The counts describe openings in
overlapping passages.

### Calibration and development

All checks agreed across 543,685 openings, 5,436,850 six-position replies and
141,444 free replies. These splits were used for development.

| Titles    | Split       | Next vs mode | Six vs mode | Absent in both | Next vs literal on that subset |
| --------- | ----------- | -----------: | ----------: | -------------: | -----------------------------: |
| Same      | Calibration |    400 / 120 |   353 / 159 |            540 |                      222 / 124 |
| Same      | Development |      88 / 20 |     98 / 27 |            104 |                        48 / 20 |
| Different | Calibration |       42 / 8 |     18 / 16 |             55 |                         27 / 9 |
| Different | Development |       18 / 2 |      12 / 0 |             20 |                         10 / 2 |

## Reproducing the check

Run from the repository root with Python 3.12 or later and a C++20 compiler on a
little-endian machine. The [code hashes](replay.sha256) were recorded before
release of reserve or test. Collection requires the original paired files. The
audit additionally requires the first writer's records for each requested split.
Both commands take explicit split names.

```bash
(cd ai/training/simple/write/replay && sha256sum -c replay.sha256)
python3 -m ai.training.simple.write.replay.collect calibrate dev different-calibrate different-dev
python3 -m ai.training.simple.write.replay.audit calibrate dev different-calibrate different-dev
```

The temporary files go under `tmp/symbols/simple/write/replay/`. The
`changed_pages` column counts articles with a different proposed answer. `up`
and `down` count articles by the sign of the total difference in correct
answers.
