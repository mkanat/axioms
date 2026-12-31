# Which words would the original writer choose?

These are the [original Literal and Prefer rules](../../../plan.md) for the
[two-way article check](../plan.md). We rebuilt both using each source in
isolation. Every query ends in a spelling of two to seven ASCII capitals
followed by an opening parenthesis. We retained the opening even at paragraph
End or when the writer had no answer.

| Source | Source pages | Source openings | Aligned there | Active omission signs | Queries on opposite pages |
| ------ | -----------: | --------------: | ------------: | --------------------: | ------------------------: |
| 01     |    3,127,378 |      20,143,927 |       740,871 |                   252 |                   370,849 |
| 23     |    3,121,781 |      20,143,543 |       741,104 |                   249 |                   369,979 |

[Preparation](prepare.py) checks each alignment against its source page, the
[page split](../../paths.py) and the original backward reading. Both unambiguous
and ambiguous alignments count once. A spelling receives a mark if it was
skipped at least ten times and more frequently skipped than retained inside
these intervals. The table counts only the marks that affect signs, which
require an ASCII initial.

The [scan](emit.cpp) aligns the preceding eight positions on each opening, marks
the participating words according to the source and records the next one and two
positions, including End. It also records literal suffixes of one through three
tokens for every eligible spelling. A literal match must itself end in that
spelling, so this restriction leaves its counts unchanged. At the paragraph
start each suffix keeps the available words even if fewer than its width. The
[reducer](../../marks/recount.cpp) counts each source separately and breaks ties
by ascending complete spelling.

The [writer](write.py) sees only the preceding positions and the opposite
source. Literal takes the longest suffix with **at least two observations**,
even if its winner occurred only once, then falls back to the eight signs when
no suffix qualifies. Prefer can substitute letters projected through the winning
bit string. Its share among **all** occurrences of the signs must exceed the
literal winner's share. In addition, the number of aligned rows after the last
word must exceed the strongest literal count there, with a repeated last word.

| Source | Last word before `(` unseen | Seen once | Seen twice or more | Both blank | Changed first token | Changed pair |
| ------ | --------------------------: | --------: | -----------------: | ---------: | ------------------: | -----------: |
| 01     |                      35,552 |    16,240 |            319,057 |         20 |                  49 |          472 |
| 23     |                      35,257 |    16,138 |            318,584 |         16 |                  70 |          136 |

Changes compare Prefer with Literal on the same query. This is an account of
decisions before scoring. **357 of 608 changed pairs follow `AG`**. In 01 its 27
aligned rows exceed the strongest pair count of 18 and fall short of the
strongest first-token count of 29. In 23 the 22 alignments fall short of both
counts of 30. One recurring spelling can make the two directions behave
differently. The directions reuse articles, and related or repeated passages can
cross pages.

## Reproduce

Use the parent [article tables](../../../../corpus/articles/README.md),
[windows and original counts](../../../README.md) and
[alignments](../../paths.py). Run from the repository root with Python 3.12 or
later, a C++20 compiler and GNU sort.

```bash
set -euo pipefail
module=ai.training.initials.realign.transfer.columns
source_dir=ai/training/initials/realign/transfer/columns
python3 -m unittest "$module.test_columns"
python3 -m "$module.prepare"
bash "$source_dir/collect.sh"
python3 -m "$module.write"
python3 -m "$module.check"
bash "$source_dir/audit.sh"
sha256sum -c "$source_dir/material.sha256"
```

The ignored directory `tmp/symbols/initial-realign/transfer/columns/` holds
`prompts.tsv` with row, column, opposite source and visible tokens, and
`outputs.tsv` with the header `row column source z pair vote_z vote_pair seen`.
Fields are separated by tabs. Coordinates start at zero. `z` and `pair` are
Literal, `vote_z` and `vote_pair` are Prefer. `seen` counts every occurrence of
the final spelling before an opening in the source, regardless of the
continuation. Missing predictions remain empty fields.

A [Python pass](check.py) reassigns paragraphs from the article table and
recounts all 1,092,112 source denominators. Each matched. It also checks the
winners at the columns queried by every 10,007th opening starting at the first,
plus the first changed pair for each source. These 290 distinct queries into the
tables had 209 observed columns and 81 absent ones. All matched. A separate
[all-articles replay](audit.py) checks implementation equivalence. All 550,308
applicable original entries matched, including ties, support counts, bit strings
and the sign denominators. All four answers matched
[the original writer](../../../write.py) at every 97th query starting at the
first, 7,638 prompts. The replay uses separate files. The two source writers
consume none of its results.
