# What do two uses share?

These are post-test illustrations. Among the [audited](README.md) test questions
with disjoint cues, keep those with a unique ±6 decision where both blinded
readers confidently agreed with the editors. Take the first right and first
wrong decision in deck order (42 and 16 available).
[Recompute their counts](explain.py) with
`python3 -m ai.training.readings.explain`.

## A distinction within `sculpture`

There are 94,909 observed positions of this folded Mass in training. For each
new use, keep any of those positions with a cue from its row within six places
on either side. These are excerpts of the cue inventories, before using any
reference information.

| Use | Some observed cues                       | Retained positions | Source                                                                                         |
| --- | ---------------------------------------- | -----------------: | ---------------------------------------------------------------------------------------------- |
| 1   | whorls, indented, suture, dense          |              2,209 | [Neptuneopsis gilchristi](https://en.wikipedia.org/w/index.php?oldid=1302839473)               |
| 2   | heavy, shell, marine, gastropods         |                544 | [Lavigeria](https://en.wikipedia.org/w/index.php?oldid=1316908651)                             |
| 3   | genre, category, artist, books           |              2,101 | [Renee Richetts](https://en.wikipedia.org/w/index.php?oldid=1346301161)                        |
| 4   | paintings, jewellery, weavings, carvings |              1,454 | [Native Americans in the United States](https://en.wikipedia.org/w/index.php?oldid=1353196708) |

No retained cue word occurs in two of the four uses. Still, 106 training
positions admit a cue from 1 **and** a cue from 2 around the very same
occurrence of `sculpture`. Their score is 106 / (2,209 + 544 − 106), about
0.04005. Compare all three pairings.

| Pairs       | Shared positions in each pair | Sum of overlap fractions |
| ----------- | ----------------------------- | -----------------------: |
| 1–2 and 3–4 | 106 and 38                    |              **0.05085** |
| 1–3 and 2–4 | 13 and 1                      |                  0.00353 |
| 1–4 and 2–3 | 21 and 0                      |                  0.00577 |

The editors chose [Sculpture (mollusc)](https://en.wikipedia.org/?curid=1934053)
for 1 and 2 and [Sculpture](https://en.wikipedia.org/?curid=26714) for 3 and 4.
The agreement concerns two different things the word represents.

Now hide all text after `sculpture`. The prefix-only rule still pairs 1 with 2.
Rewarding candidate words supported by both readings proposes `consists` for
each. It recovers the first author's next word. The second author used `more`.
These two descriptions of shell surfaces needed different constructions.

## A failure on `Titanic`

Among 11,138 observed positions, the four retained sets have sizes 71, 937, 47
and 180. They intersect **once** across all six comparisons, between 2 and 3.
The resulting pairing is 2–3 and 1–4.

| Use | Source                                                                                                       | Editorial destination                                        |
| --- | ------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------ |
| 1   | [The SpongeBob Movie: Sponge on the Run (soundtrack)](https://en.wikipedia.org/w/index.php?oldid=1351056001) | [Titanic (1997 film)](https://en.wikipedia.org/?curid=52371) |
| 2   | [Gentleman farmer](https://en.wikipedia.org/w/index.php?oldid=1340309895)                                    | [Titanic](https://en.wikipedia.org/?curid=19285924)          |
| 3   | [Rocky Taylor](https://en.wikipedia.org/w/index.php?oldid=1341677884)                                        | [Titanic (1997 film)](https://en.wikipedia.org/?curid=52371) |
| 4   | [Economy of Belfast](https://en.wikipedia.org/w/index.php?oldid=1330951758)                                  | [Titanic](https://en.wikipedia.org/?curid=19285924)          |

The film and ship readings are crossed. A single shared position wins by
default, since the two other sums are zero.

Among all 1,014 disjoint questions, this breakdown counts a position once if it
supports at least two uses. These groups were chosen after seeing the examples.
Coverage and the prevalence of each spelling can vary across groups.

| Distinct shared positions | Questions | Assignment accuracy |
| ------------------------- | --------: | ------------------: |
| 0                         |        37 |               33.3% |
| 1                         |        51 |               51.0% |
| 2–9                       |       192 |               54.7% |
| 10–99                     |       449 |               57.7% |
| 100 or more               |       285 |               61.1% |

## When did a partner help?

The following diagnostic requires opening the answers. Compare already saved
**prefix-only** proposals according to whether the two authors who linked the
same page also wrote the same next Mass. These percentages are by position over
all 1,566 test spellings.

| Actual next words of the two matched uses | Positions | Own cues | Shared support with true mate | Shared support with wrong mate |
| ----------------------------------------- | --------: | -------: | ----------------------------: | -----------------------------: |
| Same                                      |     1,172 |   49.49% |                        50.68% |                         41.25% |
| Different                                 |     5,092 |   21.13% |                        18.64% |                         18.62% |

Nearly all the difference between true and swapped partners comes from the
smaller group. In the larger group, even choosing the right reading lost ground
against using the writer's own cues. Actual next-word agreement is unavailable
when making a prediction.

The cue selections and following words above are adapted from the linked
revisions by English Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). See the
[corpus description](../corpus/links/README.md) for tokenization and provenance.
