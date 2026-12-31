# Same Masses, different orders

A paragraph can tell us which way around **two different descriptions** should
read, even after we take away every paragraph word absent from the short rows.
On a separate set of 1,643 matched pairs of articles, a writer using positions
learned from earlier pairs recovered **both** recorded orders 862 times.
Directly preferring the direction observed in each paragraph did even better,
with **900** such successes. A writer given only the unordered words cannot tell
which paragraph it is writing for.

These writers get a large advantage. They know every word the author chose,
including duplicates and punctuation, and how many positions to fill. The
[missing Mass study](delete/) removes one word and hides which position it
occupied. [Writing from the paragraph](../write/plan.md) removes all these
clues.

## The same four words

Consider two [development articles](../../corpus/descriptions/). Each gets the
same sorted input, `american and lawyer politician`. Each word occurs once in
each first paragraph. Here are the positions, counting from one.

| Article                                                                | american | and | lawyer | politician | Recorded description, case folded |
| ---------------------------------------------------------------------- | -------: | --: | -----: | ---------: | --------------------------------- |
| [A. W. Durley](https://en.wikipedia.org/w/index.php?oldid=1263188118)  |       17 |  19 |     20 |         18 | american politician and lawyer    |
| [J. L. Buckley](https://en.wikipedia.org/w/index.php?oldid=1289786015) |       19 |  21 |     20 |         22 | american lawyer and politician    |

Count all earlier short rows placing the lawyer before the politician, less the
number placing them the other way around. Each article contributes once if the
direction is unambiguous. The balance is **+2,877**. But restrict the
observations to paragraphs with politician first and at least one token in
between, as for Durley, and the balance becomes **−882**. For paragraphs with
lawyer first and a gap, as for Buckley, it is **+3,370**. The same question
applies to every pair of different words.

The two entire descriptions are familiar. In the teaching sample one occurred
171 times and the other 615 times. Both have every adjacent pair and triple
observed, counting Start and End. All six directional preferences agree on the
second wording when only the pooled short rows vote. All six agree on **the
first wording for Durley** after restricting the votes by the positions in the
new paragraph. This example would also yield to copying one run of prose. Replay
the [count trace](trace.py) from the repository root after
[preparation](reproduce.md).

```bash
uv run --no-project --python 3.13.15 python -m ai.training.descriptions.order.trace dev 1646 8556
```

We adapted the two short descriptions from English Wikipedia contributors, via
Wikimedia Enterprise,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). See the linked
page revisions and [source attribution](../../corpus/descriptions/).

## What was learned

In [the paper's terminology](../../../symbols.md#position-vs-mobility), one
occurrence supplies a Position. Many rows supply evidence of Mobility. We
observe pairs and triples of Masses in earlier short rows. For each pair we also
count which direction it takes under eight possible arrangements in its
paragraph. This lets us compare two decisions on exactly the same words.

- **Short** uses one majority over all earlier short rows for each pair.
- **Joint** asks for the majority among the articles with the same arrangement
  in the paragraph. It falls back to Short on a tie or no evidence.

Both receive the same [priorities](plan.md#choosing-an-order). Count known
triples first and known pairs second. Then count pairs of positions that agree
with the preferred directions. Break ties by observations of the complete row
and by counts of the weakest Collections. Try **all different orders** of two to
seven tokens, including repeated spellings. Credit is shared over best orders,
with the first alphabetical winner saved as the literal response. These are
choices to test the paper's ideas. They can fail even when the exact description
occurred in training.

## Development

Use 5,010,254 complete training pairs, keeping the
[separate contrast](plan.md#same-words-two-sources) aside. Of 63,833 complete
development pairs, 54,676 have two to seven short tokens and at least two
distinct spellings. They admit 63,465,080 different orders in total. An entire
multiset is **new** if it never occurred as a complete teaching description in
any order. Only the scorer checks this condition.

| Direction preference or control                                      | Exact on 15,121 new multisets |
| -------------------------------------------------------------------- | ----------------------------: |
| Choose one of the distinct orders uniformly                          |                         4.05% |
| No directional preference                                            |                        76.84% |
| Short                                                                |                        77.62% |
| Joint                                                                |                        78.78% |
| Directly follow the paragraph's direction when unambiguous           |                        78.06% |
| Reflect the paragraph directions before consulting earlier pairs     |                        75.35% |
| Pool directions, keep the distinction between touching and separated |                        78.07% |
| Pool touching and separated, keep the direction                      |                        78.80% |
| Decide Joint directions before counting known triples and pairs      |                        68.53% |

Joint improves on Short for 262 new requests and loses on 86. Among all 54,676
requests, Joint receives 93.33% and Short 92.62%. Most short multisets are
already familiar. Under the
[additional checks selected in development](limits.md), the 1,457 new multisets
with the token “and” account for 111 of the total 176.5 additional credits. On
7,276 new requests with at least one Mass absent from the paragraph, Joint gets
5,363.58 credits, Short 5,335.08 and following the paragraph 5,243. See the
[complete counts](results/dev.score.tsv).

## The same multiset with two different paragraphs

Only 25 development multisets occurred with two different orders. The
[matched comparison](plan.md#same-words-two-sources) therefore uses a separate
portion of training, every fifth ordinal starting at zero. Exclude repeated
known entity IDs from both teaching and reserve. Of 1,075,731 eligible reserve
requests, 1,643 distinct multisets had at least two observed orders. Keep the
first such article and the earliest giving a different order for each. Eight
contrasts have literally identical requests even with the paragraph endpoints
supplied.

We froze the [rules](before.sha256) before opening these contrasts. This is a
local withholding exercise. Other studies and the earlier source audit had
access to ordinary training, including these articles. Selection for conflicting
orders makes this a test of whether the paragraph matters.

| Open ordering                                     | Both right | One right | Neither | Exact across 3,286 requests |
| ------------------------------------------------- | ---------: | --------: | ------: | --------------------------: |
| Short                                             |          0 |     1,580 |      63 |                      48.08% |
| Joint                                             |        862 |       731 |      50 |                      74.71% |
| Follow paragraph direction                        |        900 |       682 |      61 |                      75.53% |
| Reflect direction before consulting earlier pairs |         51 |       680 |     912 |                      23.80% |

Using the same orders with the two paragraphs exchanged, Joint gets less credit
on 895 contrasts, more on 29 and the same on 719. Restricting each choice to the
**two recorded alternatives** yields 2,498 of 3,286 correct for Joint, 2,523 for
following the paragraph and 1,643 for Short.

- The token “and” occurs in 1,308 of the 1,643 contrasts. Without it, Joint
  favors the actual assignment 50 times, the swapped assignment eight times and
  neither 277 times.
- Retaining the first example of each [set of exchanged comparisons](limits.md)
  leaves 885 contrasts. Joint favors the actual assignment 430 times and the
  opposite assignment 20 times with 435 ties.
- In 836 contrasts a changed word pair also has reversed strict direction in the
  two paragraphs. Following the paragraph scores 93.72% there, Joint 90.49%. In
  the remaining 807 contrasts Joint scores 58.36%, following the paragraph
  56.69%.

Many of the examples test movement of two listed items. They also illustrate a
limitation. Agreement about which occupation is named first cannot show that the
writer understands either occupation. See the
[matched counts](results/reserve.paired.tsv),
[per-request totals](results/reserve.score.tsv) and
[reproduction guide](reproduce.md).
