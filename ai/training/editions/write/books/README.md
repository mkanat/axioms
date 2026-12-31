# Can one book supply origins for another?

**Yes, in this collection.** We can take all the proposed new alignments for a
training book from other books. Using them to divide its passages preserved the
improvement in exact six-position continuations over literal alignment. Almost
all of the improvement also appeared when the book was allowed to supply its own
origins.

Suppose "fight" lines up with "make war" in enough short intervals elsewhere.
Try that as an origin when dividing a longer interval in the current book. This
can expose additional votes, including votes for other changes. The
[plan](plan.md) varies which books can first suggest the origin. All 37 still
supply observed votes in the end. The readings of a book being divided
contribute their actual words and positions, even when they cannot suggest new
origins. Keep the opening placement fixed at literal alignment for every
comparison.

This follow-up uses the same training, development and test split as the
[original study](../README.md). We had already seen those results. After a
single development direction, we fixed the new comparisons and issued the test
answers. Both common controls agreed with the prior forecasts on all 3,727,525
nonempty test openings.

## Leave out one training book at a time

Each count below pools 30 directions. "Hard" requires two distinct new lexical
Masses, an unseen six and a passage clear of the prior overlap screen, as in the
[main results](../results.md). The last two columns count correct sixes and
complete endings including End, respectively, at **exactly six supplied
positions**. The other columns use all eligible openings.

| Origins for each book |      Next |       Six |    Hard | Six at six | Entire ending |
| --------------------- | --------: | --------: | ------: | ---------: | ------------: |
| Eligible              | 3,727,525 | 2,921,445 | 987,431 |    129,905 |       129,905 |
| Literal alone         | 1,954,060 |   368,400 |  13,311 |     15,667 |         2,663 |
| All books once        | 1,969,332 |   373,828 |  15,693 |     15,826 |         2,667 |
| All books twice       | 1,970,036 |   373,940 |  15,753 |     15,824 |         2,666 |
| Away once             | 1,969,490 |   374,071 |  15,652 |     15,835 |         2,670 |
| Size once             | 1,969,379 |   373,828 |  15,709 |     15,827 |         2,667 |
| Away twice            | 1,970,127 |   374,321 |  15,776 |     15,837 |         2,667 |
| Size twice            | 1,970,177 |   373,882 |  15,766 |     15,824 |         2,667 |

**Away** leaves out the book receiving the alignments. **Size** keeps that book
and removes an equal number of rows in a fixed digest order from other books.
For each destination, that restriction applies through both rounds of discovery.
The choice of additional origins changed divisions in 353,280 training pairs for
Away twice, against 364,889 for Size twice, out of 686,250 across directions.

- Away twice gained 20,325 sixes against literal and lost 14,404, with net gains
  in 25 of 30 directions. On Hard it gained 3,407 and lost 942, with net gains
  in all 30.
- Against Size twice the counts were 1,669 and 1,230, a difference of 439 or
  0.015 percentage points. The sign was positive for 23 of 30 directions. On
  Hard there were 228 gains and 218 losses, with ten directions up, eighteen
  down and two tied. Both methods gave 2,667 exact endings.
- Another round of discovery changed relatively few exact forecasts. With all
  books the second round gained 875 sixes and lost 763, with 15 directions up
  and 14 down. With Away it gained 955 and lost 705, with 21 up and 7 down.

## Match half the evidence

Smaller samples may themselves make a difference. Here 11,437 verses on each
side are available for proposing origins. All 22,875 verses supply votes. For a
passage in either half, derive its extra origins on the **same** side or on the
**other** side. Each of three partitions keeps whole books together. A fourth
comparison alternates rows, allowing neighboring passages to fall on opposite
sides. These are separate comparisons on the same openings.

| Two rounds        | Other sixes | Same sixes | Other only | Same only | Directions up / down | Other Hard | Same Hard |
| ----------------- | ----------: | ---------: | ---------: | --------: | -------------------: | ---------: | --------: |
| First book split  |     374,079 |    374,066 |      4,240 |     4,227 |              20 / 10 |     15,572 |    15,776 |
| Second book split |     374,087 |    374,054 |      4,335 |     4,302 |              16 / 14 |     15,634 |    15,649 |
| Third book split  |     373,914 |    374,071 |      3,188 |     3,345 |              12 / 17 |     15,784 |    15,765 |
| Alternate rows    |     374,212 |    374,080 |      2,170 |     2,038 |              19 / 10 |     15,750 |    15,668 |

The small aggregate differences conceal thousands of exchanges. Hard and the
full set can move in opposite directions. The first split also gives fewer sixes
needing two new words on the other side, 31,746 against 31,938. The method
clearly can reuse evidence gathered in other books. These comparisons give
little support for requiring such separation to improve writing.

## How widely do the differences extend?

After seeing the results we also [grouped](breadth.py) the signed differences in
sixes over all openings and directions at the same passage address and then
within each test book. This counts each address once, including when several
pairs of related editions contributed. The raw gains and losses must still agree
with the first scorer.

| Two rounds                 | Passages up / down | Books up / down |
| -------------------------- | -----------------: | --------------: |
| Away vs Size               |          526 / 433 |          14 / 2 |
| Away vs literal            |      1,962 / 1,316 |          13 / 4 |
| First split, Other vs Same |          910 / 934 |           7 / 9 |
| Second split               |          963 / 974 |           7 / 8 |
| Third split                |          772 / 836 |          7 / 10 |
| Alternate rows             |          606 / 592 |           9 / 5 |

The remaining addresses out of 4,480 and books out of 17 tie. The weighted
totals can favor one choice even when fewer passages favor it. These signs
describe breadth. The overlapping requests, common sources and shared
translations limit statistical independence.

## Reproduction

Follow the [main replay](../reproduce.md) first. This extra comparison uses
about 2.3 GiB of local ledgers. Run from the repository root.

```sh
p=ai/training/editions/write
d=tmp/symbols/editions/write
m=ai.training.editions.write
python3 -m "$m.books.split"
sha256sum --quiet -c "$p/books/before.sha256"
for s in dev test; do python3 -m "$m.books.run" "$s" --workers 2; done
sha256sum --quiet -c "$p/books/issued.sha256"
for s in dev test; do python3 -m "$m.books.score" "$s"; done
python3 -m "$m.books.breadth"
for f in "$p/books/results/"*; do cmp "$f" "$d/books/$(basename "$f")"; done
python3 -m "$m.compare" "$p/books/results/test.counts.tsv" --metric six --baseline raw
python3 -m "$m.compare" "$p/books/results/test.pairs.tsv" --metric six_gain --contrast six_loss
python3 -m "$m.compare" "$p/books/results/test.breadth.tsv" --metric gain --contrast loss
```

The [counts](results/test.counts.tsv) give denominators as the available row,
including training sites and changed divisions for each method. Read gains and
losses for the **first** method in the [paired](results/test.pairs.tsv) and
[book](results/test.breadth.tsv) tables. The latter adds columns for passage
addresses and directions within the book. The
[development counts](results/dev.counts.tsv) and
[development pairs](results/dev.pairs.tsv) cover only asv to bbe.
