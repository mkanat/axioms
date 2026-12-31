# Replaying the initials writer independently

We recovered **every checked decision** in the [main study](../README.md) on
400,530 development openings and 406,365 test openings. These include the
choices at 3,987 paragraph starts and 10 final marks in test. The three primary
writers each left one test opening unanswered. A blank counted as a miss.

| Test request | Literal hits | Revised hits | Prefer hits | Prefer uses | Same as Literal | Gains | Losses |
| ------------ | -----------: | -----------: | ----------: | ----------: | --------------: | ----: | -----: |
| Next token   |       92,735 |       93,674 |      93,832 |       6,627 |             480 | 1,448 |    351 |
| Pair         |       76,665 |       77,776 |      77,899 |       8,107 |             539 | 1,531 |    297 |

The pair decision retained Literal on 153 equal shares. Of the proposals passing
that first comparison, 139 had a positive tie at Prefer's last-word comparison,
including 15 singletons. Prefer rejected all 139. As a sensitivity check we
removed changes with a tie for either the Literal answer or the contributing
positions. The remaining 6,201 pair changes gave 1,271 gains and 258 losses. For
one token the 5,072 remaining changes gave 1,202 gains and 305 losses.

Prefer proposed 860 pairs whose first token was absent from training even after
folding case. These proposals contained 807 distinct spellings. Only 217 of the
openings actually continued with capitals and a close. Prefer got 67 pairs
exactly right across 64 spellings. Literal got 28 right on the same 860
openings. This is a small, proposal-selected subset.

## What was independent

[Collect](collect.cpp) read 3,559,279,376 original token positions in the
training text. It considered each alignment from left to right, minimizing the
sum of powers of two for the contributing distances. Each nearer position costs
less than any farther one. Choosing the closest valid positions from the right
as in the [plan](../plan.md) gives those same minimum distances, since it leaves
every earlier candidate available.

[Tally](tally.cpp) grouped the 40,287,470 openings by sorting. Lexical order
resolved ties. [Verify](verify.py) checked the counts and winners in all
19,194,850 entries for the revised pattern and three literal widths, every
interior spelling's counts and both training vocabularies. The 127,406 held-out
article IDs were disjoint from training and each other.

The independent writer used the prefix alone with training tables and compared
exact fractions. We checked the coordinates, Literal, Revised, Prefer, Seen and
both trigger flags on each request, plus the conditional Literal, Revised and
Mix decisions. We then rescored the raw stream against the
[development](../dev.txt) and [test](../test.txt) reports, including page
contrasts. The comparison shares the original tokenization and splits. It reuses
the corpus overlap flags solely to check the reported clear subset. Different
pages can repeat text.

## Reproduce

After the main run, use Bash from the repository root. The local binary records
require the two programs to use the same platform. Allow about 3 GiB of scratch
space. The unit tests need no corpus.

```bash
d=ai/training/initials/checks
w=tmp/symbols/initial-audit
mkdir -p "$w"
g++ -std=c++20 -O3 "$d/collect.cpp" -o "$w/collect"
g++ -std=c++20 -O3 "$d/tally.cpp" -o "$w/tally"
"$w/collect" tmp/symbols/articles/train.txt "$w"
"$w/tally" "$w"
for n in 0 1 2 3
do
    LC_ALL=C sort --parallel=1 -S 256M -t$'\t' -k1,1 -T "$w" "$w/$n.tsv" -o "$w/$n.sorted"
done
python3 "$d/verify.py"
python3 -m unittest ai.training.initials.checks.test_verify
```
