# Full training closure reaches almost every pair

On Brown the [shared column rule](../closure/README.md) proposes 63.69% of all
distinct Mass pairs in one pass and **99.97%** in three. With a shared Start and
End, **every pair of ordinary Masses that can occur in distinct rows** is
proposed within two passes. This is exact enumeration. It shows how little a
final yes by itself tells us about two words under this rule.

Begin with identical Masses aligned. For each known unordered pair use all
realizations in two distinct rows, putting each occurrence at zero. Any two
Masses at the same signed offset become a new pair. Reuse of rows on later steps
is allowed. These proposals concern shared positions. No preference between
alternatives, interchangeability or Meaning is inferred.

## Counts

The [plan](plan.md) uses all prepared Brown training rows with casefolding and
punctuation. Books and the boundary variant are follow-ups. Boundaries are two
additional common Masses in the last column. No held-out data enter the search.

| Quantity                               |       Brown |       Books | Brown with boundaries |
| -------------------------------------- | ----------: | ----------: | --------------------: |
| Rows                                   |      45,583 |      46,001 |                45,583 |
| Masses                                 |      44,017 |      28,699 |                44,019 |
| Distinct unordered pairs               | 968,726,136 | 411,801,951 |           968,814,171 |
| Both confined to the same single row   |      12,009 |       6,775 |                12,009 |
| Upper bound from possible final shifts | 968,528,053 | 411,622,316 |           968,802,161 |
| New on pass 1                          | 617,011,946 | 300,276,766 |           652,367,017 |
| New on pass 2                          | 351,358,186 | 111,343,773 |           316,435,144 |
| New on pass 3                          |      70,443 |       1,777 |                     0 |
| Final reached                          | 968,440,575 | 411,622,316 |           968,802,161 |
| Upper bound minus reached              |      87,478 |           0 |                     0 |

A final shift needs a realization of the target pair in two distinct rows and a
different pair key at some shared nonzero offset from it. That key may be an
identity. Counting targets with any such opportunity gives the upper bound,
whether or not the other key is ever reached. The search checks one more pass
with no additions.

With both boundaries the 12,009 pairs confined to one row have no realization.
Start versus End admits no common nonzero shift. These exclusions account for
the whole gap to all pairs. Adding boundary markers, useful for orienting a
line, thus makes this particular test of shared Mobility indiscriminate among
eligible ordinary words.

There is a simple sufficient condition for the two-pass result on ordinary
words. Suppose every ordinary row length from one through the maximum occurs.
Number interior positions from one. For two occurrences in distinct rows at
positions i and j, equal positions align directly from Start. If i < j, back up
both by i. This gives Start and position j−i in the second row of length n. The
latter position has n−j+i ordinary successors, between 1 and n−1. Aligning End
with that of a row of this shorter length therefore gives the needed Start and
token pair on pass one. Shifting forward by i in the original rows gives the
target on pass two. Swapping rows handles i > j. Brown has gaps in its length
inventory, so its result rests on the search.

## Exact search and a trace

[The search](close.cpp) stores a packed bit for each reached pair in each pass
and retains the token positions separately.

1. Group every observed target by its origin Mass and signed offset. Two
   distinct targets in a group align unless both are confined within that group
   to the same single row. This criterion is necessary and sufficient because
   either target with two rows can avoid any one forbidden row. Large groups add
   a whole bit mask at once with those conflicts removed.
2. For each remaining pair scan its possible last steps backwards, including all
   occurrence pairs in distinct rows and all common shifts. Stop at the first
   parent in the previous pass. Read only the previous table and add to a copy.
   This enumerates exactly the same moves as shifting every reached origin
   forwards, by reversal of the shift. Induction gives the first arrival pass
   for every pair. Failure to add any pair certifies a fixed point.

[The counts and examples](counts.txt) include the first new pair in encounter
order on each later expanding pass. In Brown, two occurrences of the same
closing quotation mark align `believes` with `vladilen` at −8. Reopening these
aligns a period with `semenov` at +1. Reopening that pair gives `sabbath` and
`vladilen` at −1. Row 1098 supplies one side all three times. Multiple steps do
not imply independent observations.

The C++ process for Brown alone took about nine seconds and 0.93 GiB peak
resident memory here. Each pass table takes approximately V² bits for V Masses.
Reversing a missed pair can still require the product of its occurrence counts
times the maximum row length. The observed costs need not carry over to much
larger vocabularies or many passes.

## Reproduce

Use [prepared data](../../corpus/README.md), Python 3.12 or newer and a C++20
compiler accessible as `g++`. From the repository root run

```sh
python3 -m unittest ai.training.allpairs.saturation.test_run
python3 -m ai.training.allpairs.saturation.run
```

[Tests](test_run.py) compare every arrival pass and the upper bound against
literal forward shifts on all 495 four-row multisets of two-token strings over
three Masses, plus unequal widths, repeats and groups spanning multiple machine
words. The [driver](run.py) verifies the printed witnesses against the original
rows.

To replay any training pair, substitute two casefolded tokens below. Each step
lists the pass, both zero-based target row and column addresses, the forward
shift, then the two parent Masses. Read from the target back to an identity.
Depth −1 means unreached.

```sh
mkdir -p tmp/symbols/allpairs/saturation
g++ -O3 -std=c++20 ai/training/allpairs/saturation/close.cpp -o tmp/symbols/allpairs/saturation/close
python3 -c 'import sys
for row in sys.stdin: print(*row.casefold().split())' < tmp/symbols/brown/train.txt | tmp/symbols/allpairs/saturation/close sabbath vladilen
```
