# Which arrangements survive a third position?

The [pair study](../pairs/development.md) left many placements satisfying every
signed offset. Three pair observations can come from three different paragraphs.
What happens when we require all three Masses together?

Following the [paper](../../../../symbols.md), let a pair with its observed
separation serve as one Collection. Ask whether a third Mass has ever occurred
at its assigned position relative to **that occurrence** of the pair. Keep the
spacing, with intervening Masses free. Each such question contributes one point
if it has any witness. The [plan](plan.md) specifies which choices to keep and
which counts to compare. No writer has access to this exercise.

## Put the middle four Masses in order

Keep the first and sixth Masses fixed. Use one cut per development article.
Require six familiar Masses in a new combination, a
[clear paragraph](../README.md), and every signed pair observed for the author's
order and at least one distinct alternative. Only orders with all fifteen signed
pairs qualify. This left **15,584** openings and **232,850** orders.

The table gives average credit for the author's order. An opening gives one
point, shared equally among the highest scoring orders. Neutral ties all
available orders. Within each row the choices are identical for every
comparison.

| Orders retained               | Openings | Neutral | 4 contiguous triples | 4 fully separated triples | 16 with any gap | All 20 |
| ----------------------------- | -------: | ------: | -------------------: | ------------------------: | --------------: | -----: |
| All qualifying                |   15,584 |  10.70% |               56.78% |                    21.19% |          69.08% | 78.37% |
| All six Masses alphabetic     |    5,475 |  10.78% |               63.15% |                    22.40% |          74.46% | 83.54% |
| Same four contiguous verdicts |    8,401 |  34.97% |               34.97% |                    46.01% |          74.06% | 74.06% |
| All four contiguous witnessed |    6,709 |  33.97% |               33.97% |                    46.09% |          73.77% | 73.77% |
| All four, also alphabetic     |    1,844 |  38.07% |               38.07% |                    51.80% |          80.91% | 80.91% |

Without matching local evidence, four contiguous triples gave much more
information than the four fully separated triples. The latter have the same
number of chances to match, but none of their three positions touch. Once every
order had all four contiguous triples witnessed, the fully separated triples
still distinguished orders. Including all sixteen triples with any gap improved
agreement on 5,528 of those 6,709 openings and reduced it on 800. The remaining
381 tied the neutral credit. Across all 15,584, breaking ties among contiguous
winners with the sixteen others gave 77.80%.

Treating every question as a requirement would exclude most authors. Of the
15,584 openings, the author had all twenty triples witnessed in only 2,806 and
alone met all twenty in 2,052. Another 2,259 alternative orders also met them
all. A missing witness can occur in a legitimate arrangement.

## Exchange two actual replies

Take two openings with the same last k positions and different Masses just
before those. Both authors supplied new sixes. Keep only comparisons with all
thirty signed pairs crossing the two cuts witnessed in **both** assignments. The
replies keep their internal order.

At each opening 40 triples of span up to five cross the cut. Ten end at the
first proposed Mass and use only visible origins. Two of the forty are
contiguous, including one ending at the first proposed Mass. Below, require all
contiguous crossing triples present under both assignments. Require different
alphabetic first answers, alphabetic shared endings and alphabetic Masses
immediately before those endings. Each entry gives **original wins / ties /
exchange wins**.

| Shared positions k | Exchanges | All contiguous | Only first proposed Mass, 10 triples per cut |    All 40 per cut |
| -----------------: | --------: | -------------: | -------------------------------------------: | ----------------: |
|                  1 |     1,534 |  0 / 1,534 / 0 |                            1,005 / 301 / 228 |  1,287 / 81 / 166 |
|                  2 |     1,630 |  0 / 1,630 / 0 |                            1,014 / 355 / 261 | 1,246 / 139 / 245 |
|                  3 |       581 |    0 / 581 / 0 |                              285 / 192 / 104 |   335 / 131 / 115 |
|                  4 |       130 |    0 / 130 / 0 |                                 53 / 55 / 22 |      53 / 55 / 22 |

For k at least two, the contiguous counts must tie even without requiring them
all present. At k = 4 every distinguishing triple involves the earliest visible
Mass and the first proposed Mass. Only their spacing with one of the four shared
Masses can change the score. Both sides already have strong local support. This
is a choice between given candidates. It does not establish the quality of an
unconstrained completion.

### A successful choice and a failure at four shared positions

The [example script](examples.py) takes the first qualifying example of each
outcome in the existing order. The excerpts credit each article's contributors
and identify the specific revision, from the
[Wikipedia corpus](../../../corpus/links/README.md) under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). They are
case-folded, spaced and marked at the cut.

- [Pitted stingray](https://en.wikipedia.org/wiki/Pitted_stingray)
  ([revision](https://en.wikipedia.org/w/index.php?oldid=1314533766)) reads
  `half as long as the | disc`.
- [Meadows Field Airport](https://en.wikipedia.org/wiki/Meadows_Field_Airport)
  ([revision](https://en.wikipedia.org/w/index.php?oldid=1352785554)) reads
  `almost as long as the | existence`.

The assigned choices had 19 of the 20 first-position observations, the
exchange 14. The earlier of the two shared occurrences of `as` made two
distinctions. The later occurrence made another two and `long` made one. Each
observation included the earliest visible Mass, the indicated shared Mass and
the proposed first Mass, with their exact displacements.

- [Walter Fong](https://en.wikipedia.org/wiki/Walter_Fong)
  ([revision](https://en.wikipedia.org/w/index.php?oldid=1132600751)) reads
  `established a reputation as a | key`.
- [Divorce mill](https://en.wikipedia.org/wiki/Divorce_mill)
  ([revision](https://en.wikipedia.org/w/index.php?oldid=1323134750)) reads
  `gained a reputation as a | divorce`.

Here the original had 14 and the exchange 16. The exchange gained one joint
observation involving the earlier `a` and one involving `reputation`. The
distinguishing positions capture usage. They cannot tell us uniquely whether
grammar, topic, repeated phrases or different Meanings explain a choice.

The [larger Collection comparison](../depth/README.md) repeats these choices
with four, five and six positions.

## Reproduce

Use the same saved [pair panels](../pairs/README.md). The literal comparison
also requires their one-site widths. Add `--pilot` to the four run, audit and
report commands to use the small copy.

```bash
sha256sum --quiet -c ai/training/prose/overlap/collections/before.sha256
python3 -m unittest ai.training.prose.overlap.collections.test_collections
python3 -m ai.training.prose.overlap.collections.run dev
sha256sum --quiet -c ai/training/prose/overlap/collections/results/dev.sha256
python3 -m ai.training.prose.overlap.collections.audit dev
python3 -m ai.training.prose.overlap.collections.audit dev --literal
python3 -m ai.training.prose.overlap.collections.report dev
python3 -m ai.training.prose.overlap.collections.examples dev
```

The [scanner](observe.cpp) retained 1,932,992 ordered triples and the first
training location at each of ten alignments. Development took twelve minutes on
one CPU with peak resident size below 500 MiB. The [audit](audit.py) verified
10,624,211 positive witnesses, all 232,850 orders and 57,800 crossing
placements. The independent one-site widths agreed with all 165,950 eligible
author and exchange contiguous decisions. A separate full replay checks absences
on the pilot. See the [counts](results/dev.txt) and
[digests](results/dev.sha256). The `one_gap` column uses the twelve triples with
exactly one adjacent pair. The `two_gaps` column uses the four fully separated
triples.
