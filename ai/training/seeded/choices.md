# How much does the number of alternatives matter?

For each of 2,917 new positions in held-out book paragraphs, keep the **ranking
of possible words fixed**. Give the writer the correct word and one alternative
chosen uniformly among all other eligible words. The chance of choosing
correctly is **77.04%**. Offer the correct word and 99 alternatives instead and
it falls to **9.81%**.

The [original comparison](README.md#choosing-without-supplied-answers) changed
two things at once. It supplied one alternative and chose that word from the
answer's own band of training counts. This follow-up separates the two effects.
We chose these checks after seeing the original scores. They reuse the same test
positions.

## Keep the ranking fixed

Use the same [open search](follow.py). A prompt gives just one Mass. Eligible
words consist of letters, occur 128 to 8,191 times in training and lie outside
the [list of origins](../meaning/probes.txt). Among the 256 most frequent
eligible prefixes, take every occurrence followed by a different eligible Mass
that never followed it in training. The 2,917 positions are a subset of 73,514
positions after those prefixes. In WikiText 177 of 4,277 qualify. Membership in
these subsets depends on the withheld answer.

**Mass** uses the 461 spellings from the first list without any supplied
pairings. For each new candidate, compare its signed positions to the positions
of the prefix's observed followers. Sum the sizes of the intersections and
divide by the sum of the sizes of the unions. **Frequency** uses just the
candidate's training count.

Vary how many competitors appear alongside the author's word. Take distinct
alternatives uniformly without replacement from one of two pools.

- **All** permits every eligible candidate. The prefix itself and all observed
  followers remain excluded. Including the actual word, the mean number of
  choices is 21,374.5 in PG-19 and 25,222.1 in WikiText.
- **Band** also restricts every candidate to the same count band as the actual
  word (128–255, 256–511, and so on). This gives extra information about the
  answer. The corresponding means are 3,627.9 and 3,674.4.

## First choice with a supplied list

Each column gives expected credit on **all** qualifying positions. Split ties
evenly, including ties at zero. The list size includes the correct answer. Only
report sizes possible at every position. The smallest count band on a question
has 643 choices in PG-19 and 814 in WikiText.

| Corpus and pool | Ranking   |      2 |      5 |     20 |    100 |   500 | 1,000 |
| --------------- | --------- | -----: | -----: | -----: | -----: | ----: | ----: |
| PG-19, all      | Mass      | 77.04% | 52.66% | 26.43% |  9.81% | 2.86% | 1.61% |
| PG-19, all      | Frequency | 69.13% | 41.19% | 16.14% |  4.24% | 0.96% | 0.49% |
| PG-19, band     | Mass      | 71.86% | 44.29% | 18.85% |  5.66% | 1.30% |     — |
| PG-19, band     | Frequency | 54.79% | 24.77% |  7.95% |  2.77% | 0.87% |     — |
| WikiText, all   | Mass      | 80.46% | 59.70% | 33.03% | 13.23% | 3.64% | 1.68% |
| WikiText, all   | Frequency | 75.56% | 47.90% | 21.09% |  6.40% | 1.21% | 0.49% |
| WikiText, band  | Mass      | 72.94% | 47.12% | 20.71% |  6.11% | 0.57% |     — |
| WikiText, band  | Frequency | 57.16% | 24.89% |  5.99% |  0.59% | 0.00% |     — |

At a fixed list size, making the alternatives similar in frequency made the task
harder. Choosing the more frequent of the author's word and one random rival
earned 69.13% in PG-19. Matching their count bands reduced that to 54.79%. Using
signed positions retained more of the advantage over a coin toss.

## Search the whole pool

Here are total credits with no reduction of the pool, using the same rankings.
As in the original open test, require positive support to write a word. Mass
gave the correct word no support at 11 PG-19 positions and zero WikiText
positions.

| PG-19, 2,917 positions | First | First five |
| ---------------------- | ----: | ---------: |
| All, Mass              |     3 |         10 |
| All, Frequency         |     1 |          4 |
| Band, Mass             |    10 |         43 |
| Band, Frequency        |  2.85 |      14.25 |

In WikiText all four comparisons earned **zero** in the first five. When
searching a whole pool, restricting by band reduces the number of competitors.
Even that information left thousands of candidates in a typical search.

One further limit comes from the prompt itself. Only 250 different one-word
prefixes account for the 2,917 PG-19 positions. A writer that always returns the
same word after a given prefix can score at most **470** on that set, even with
advance knowledge of all the answers. For this upper bound count the most
frequent qualifying answer per prefix in test and sum. The corresponding
WikiText bound is 120 of 177, on 112 prefixes. The bound applies to the whole
**All** pool. Giving a list or a count band makes it possible to give different
answers to identical prefixes.

## How to count the lists

Let $N$ be the pool size, $L$ the number of strictly lower scores and $E$ the
number tied with the actual word, including that word. Of the $\binom{N-1}{k-1}$
lists of size $k$ containing it, only lists with no higher score can give it
credit. Among all $k$-element subsets without a higher score,
$\binom{L+E}{k}-\binom{L}{k}$ contain at least one tied leader. Split each such
list's one credit among its leaders. By symmetry each of the $E$ words gets the
same total across these lists, with zero for lists from which it is absent. Thus
the expected credit conditional on the answer being present is

$$
\frac{\binom{L+E}{k}-\binom{L}{k}}
     {E\binom{N-1}{k-1}}.
$$

This counts every possible list without a random draw. Positions share words and
documents. Repeated uses count each time. The percentages describe the specified
lists and texts, with no judgment of how well an alternative might also fit.

After [preparing the corpora](../corpus/README.md), run from the repository
root. The [tests](test_choices.py) enumerate all lists in small examples and
check the old one-rival and open scores separately.

```sh
python3 -m unittest ai.training.seeded.test_choices
python3 -m ai.training.seeded.choices pg19
python3 -m ai.training.seeded.choices wiki
```
