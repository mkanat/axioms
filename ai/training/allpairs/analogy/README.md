# Which relationship does cat → kitten demonstrate?

From 28 directed examples in PG-19, the immediate left origin `young` led every
time we withheld two whole families. **It still led when we deliberately gave
every demonstration the wrong partner.** There is enough here to identify a
common direction. Identifying who goes with whom needs a further comparison.

The [plan](plan.md) extends the [age study](../../scale_meaning/age.md). We knew
its results on both corpora. We reuse its
[16 kinds](../../scale_meaning/age.txt) and their plural forms. Each of eight
folds holds back one line and the corresponding plural line. For example, none
of the forms on the cat and dog lines participates as a demonstration when we
test either family. Their ordinary corpus uses remain visible. These related
comparisons with supplied directions reuse previously studied examples.

## Turn each demonstration into a row

Across the casefolded training paragraphs, take every signed immediate neighbor
as a column. For each column $f$, let $p_f(x)$ be the fraction of all uses of
$x$ displaying it. A row $x\to y$ records the sign of $p_f(y)-p_f(x)$ in every
column. A second version uses simultaneous left and right neighbors from the
same occurrence. The denominators include boundary uses. Missing words tie.

Take all columns with the most positive entries in the 28 demonstration rows. On
each held-out row add their signs and take the sign of the sum. A column absent
in all demonstrations cannot win. No particular word or side is required.

- On PG-19, 1,302 of 77,265 signed neighbors favor kitten over cat. Adding dog →
  puppy leaves 267 perfect columns. Adding horse → foal leaves 46. With the full
  folds, `young _` wins six alone and shares two with `tiny _` or `her _`. Of
  365,525 joint frames, `young _ ,` leads seven alone and shares one. The
  WikiText counts are 12,992 neighbors and 36,174 frames.
- We replicated the earlier left-only totals of 48,483 origins with best
  agreement 30/32 and 6,956 with best 20/32 respectively. With either side
  available, only three of the 256 ways to reverse whole lines together with
  their plurals attain at least 30 on PG-19, including the original and full
  reversal. In the latter, `common _` favors the base on **32/32**. These
  directions also separate rare and frequent words.

Counts give correct / wrong / tied, always relative to the original direction.
Isolation removes paragraphs containing more than one distinct spelling from the
62 prompt words before both induction and comparison.

| Direction on four held-out examples per fold |  PG-19 | WikiText |
| -------------------------------------------- | -----: | -------: |
| Choose the rarer word                        | 32/0/0 |   29/3/0 |
| Signed neighbor                              | 25/2/5 |  13/13/6 |
| Signed neighbor in isolation                 | 29/3/0 |   5/22/5 |
| Simultaneous frame                           | 26/6/0 |   8/19/5 |
| Reverse demonstrations                       | 0/30/2 |  12/15/5 |
| Exchange demonstration partners within lines | 26/2/4 |  10/18/4 |

Isolation makes `young _` unique in all eight PG-19 folds and gains five correct
decisions while losing one. On WikiText it gains one and loses nine. Importing
the original PG-19 leaders unchanged and counting their uses on WikiText gives
20/6/6, gaining seven and losing none over local induction. Exchanging partners
in the demonstrations was an exploratory control. The altered demonstrations
include cat → puppy and dog → kitten wherever those families are used.

## Exchange partners in the test

Let $S(x)$ sum the selected proportions. With $D(x,y)=S(y)-S(x)$,

$$
D(a,b)+D(c,d)=D(a,d)+D(c,b).
$$

Both assignments contain exactly the same terms. A score of this form cannot
settle the pairing, however many origins feed it. Summing signs can escape the
identity, but often both alternatives are on the intended side.

For each line, ask each base to choose a partner individually, then compare the
total for the two intended links with the total after exchanging partners.
Direct use counts all occurrence pairs up to eight positions apart in the same
paragraph, divided by the geometric mean of word counts. The shared frame score
uses the intersection over union of the two sets of isolated joint frames.

| Score         | PG-19 individual | PG-19 assignment | Wiki individual | Wiki assignment |
| ------------- | ---------------: | ---------------: | --------------: | --------------: |
| Difference    |          16/16/0 |           0/0/16 |         14/14/4 |          0/0/16 |
| Sum of signs  |           5/6/21 |           2/2/12 |         11/12/9 |          3/3/10 |
| Direct use    |           30/2/0 |           16/0/0 |          24/2/6 |          14/0/2 |
| Shared frames |          18/14/0 |           11/5/0 |         13/17/2 |           8/8/0 |

## Ask for the actual word

Start with every Mass except the base in each corpus (4,479,678 and 546,762
Masses before exclusion). Rank positive direct uses only. Try filtering by
rarity relative to the base or by a positive transferred vote. Count one
specified spelling, last place in a tie. Each cell counts hits out of 32.

| Corpus and filter | First | Top ten | Top hundred | Anywhere |
| ----------------- | ----: | ------: | ----------: | -------: |
| PG-19 direct      |     1 |       6 |          13 |       31 |
| PG-19 rarer       |     2 |       6 |          15 |       31 |
| PG-19 inferred    |     1 |      13 |          24 |       25 |
| WikiText direct   |     0 |       0 |           8 |       26 |
| WikiText rarer    |     0 |       0 |           8 |       24 |
| WikiText inferred |     0 |       5 |          11 |       12 |

The inferred filter gains eight top-ten hits and loses one on PG-19. Kitten
rises from 25 to 5 among 39,218 candidates reduced to 3,535. Mouse, dog and
kittens take the first three places. Puppy rises from 61 to 4 and foal from
2,170 to 126. Only calf for cow comes first. On WikiText the filter gains five
and loses none. Zero direct evidence still precludes retrieval.

Keep the same pool sizes but select the rarest candidates (ties by index) and
neither corpus has a top-ten hit. Uniform subsets give 0.94 and 0.66 expected
hits. If we force those subsets to preserve the filter's actual inclusions and
exclusions of the designated answers, the expectations rise to 17.73 and 5.42.
These use the hypergeometric probability of retaining at most nine other
candidates scoring at least as high. The filter retains many answers but also
unusually strong rivals in the books. The evidence supports narrowing a search.
It cannot separate senses, eliminate repeated passages or establish that the
recovered direction uniquely means age.

## Reproduce

Use the [prepared corpora](../../corpus/README.md) and their
[training indexes](../../completion/README.md). The two passes check word and
neighbor counts against one another. The trace includes every rank and fold
leader. The run took about 20 seconds and 700 MiB with cached indexes.

```bash
mkdir -p tmp/symbols/allpairs/analogy
g++ -std=c++20 -O3 ai/training/allpairs/analogy/scan.cpp -o tmp/symbols/allpairs/analogy/scan
python3 -m unittest ai.training.allpairs.analogy.test_run
python3 -m ai.training.allpairs.analogy.run
```
