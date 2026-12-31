# Can answers identify the question?

**Often, given examples of a consistent request.** On 194 new triples of Masses,
answering two requests separately from example answers got 11,056 of 12,416
decisions right over 32 trials. Even a perfect single answer per triple could
get at most 6,944 right. We simulated the requests with training observations.
They supply extra information that closing the text under further comparisons
cannot supply on its own.

## Treat a series of decisions as an origin

In [questions](../questions/README.md) each triple asks which of two similarly
frequent alternatives is closer to an origin. Direct counts occurrences
immediately following the origin. Flanks counts matches of both neighbors, up to
the smaller multiplicity. The other 14 comparisons change positions or pool
them. This follow-up uses that study's training halves A and B, with its
published results known. The [plan](plan.md) preceded scoring here.

Take a list of triples. Each question supplies a row of answers in B. A
requester supplies one more row, made in A by applying one question whose
identity we hide. Align on the same triples, count agreements less disagreements
with that row, and use the unique positive leader in B on new triples. Ties in
either row supply zero evidence. Abstain without a leader or when its new answer
ties. This extends the [paper's](../../../symbols.md) alignment and counting to
comparisons themselves. The choice of agreement rule and the finite menu are
supplied. No words or grammar categories are singled out.

All 912 demonstration Masses are distinct from the 910 evaluation Masses,
including alternatives. We check this and train/test group separation. Neighbors
can recur, and B rows for different Masses may share sentences. Each training
half contributes 160 uses per Mass, test 32. All requests see exactly the same
demonstration triples within a trial. Selection uses B before revealing A's
answers. Predictions use B alone once the question is chosen.

## Which examples help?

Each cell counts exact question recoveries out of 512 (16 requests × 32
shuffles). Uniform samples from 414,960 triples. Conflict samples the 4,443
where B Direct and Flanks oppose. Split favors triples maximizing the smaller
number of strict B answers on either side across all 16 questions.

| Examples | Uniform | Conflict | Split |
| -------: | ------: | -------: | ----: |
|        1 |       6 |        0 |     0 |
|        4 |      56 |       41 |    17 |
|       16 |     137 |      177 |   241 |
|       64 |     240 |      316 |   388 |

A perfect eight against eight split leaves at least eight questions tied for
first after one strict answer. Only six triples split perfectly. All Split
trials start with these six. With 64 examples, Split recovered Direct in 29
trials, Flanks in 31, direct −2 in 27 and shared (−2,+2) in only 13. The latter
two were outside the earlier study's three position targets.

**Coverage could explain the gain.** At 64, Split elicited 25,133 strict A
answers out of 32,768, Uniform 18,785. After seeing results, we resampled on
training alone, matching exactly which B comparisons decided on each card
without matching their directions. This gave 25,388 strict answers and 387
recoveries. Split alone recovered 57, the control alone 56. They shared 525 of
2,048 cards. We cannot credit balanced disagreement separately.

## What carries to new Masses?

Of 413,140 evaluation triples, B Direct and Flanks opposed on 3,952. Both test
questions decided on 194 of those, opposing on 171. A single answer thus wins at
most 171 + 2 × 23 = 217 times per trial. Counts below combine both requests on
these same 194 triples over 32 trials, with 64 examples each. The rows are
dependent repeats.

| Rule                               |  Right | Abstained | Wrong |
| ---------------------------------- | -----: | --------: | ----: |
| Vote of B questions                |  6,176 |       576 | 5,664 |
| Majority side of Split answers     |  5,660 |       582 | 6,174 |
| Uniform                            |  6,029 |     5,140 | 1,247 |
| Conflict                           | 11,006 |       593 |   817 |
| Split                              | 11,056 |       589 |   771 |
| Split, flip every fourth answer    |  9,881 |     1,328 | 1,207 |
| Split, rotate answers one place    |  3,617 |     4,694 | 4,105 |
| Split, reverse all answers         |  1,959 |     4,161 | 6,296 |
| Split, remove requested comparison |  9,347 |     1,272 | 1,797 |
| Use named comparison               | 11,616 |         0 |   800 |

Split reversed 5,107 Vote losses and 489 wins. Removing Direct still allowed a
sum including Direct, selected 31 times. Removing Flanks hurt more. This tests
related proxies and leaves discovery of a truly missing operation open.

The conflict subset favors identifying the question. Across **all** strict test
decisions, Split won fewer Direct cases than Vote (84,170 vs 88,096 across
trials) while also losing fewer (7,103 vs 51,552). On shared (−2,+2) it improved
on Vote 251,927 times and worsened 256,643 times counting abstentions between
wrong and right. Recovering a request does not ensure that its observations
repeat. Neither the demonstrations nor the test establish human intent or
meaning.

## Reproduce

Prepare [Tatoeba](../../corpus/tatoeba.md), then run from the repository root
with Python 3.12 or later. Skip the first command if the earlier observations
already exist. The last three commands print [counts](counts.txt) in order. In
the prediction table, static rules count each triple once. Other rules count it
32 times. The last two columns count strict reversals against Vote.

```sh
python3 -m ai.training.allpairs.questions.observe
python3 -m unittest ai.training.allpairs.purpose.test_purpose
python3 -m ai.training.allpairs.purpose.route
python3 -m ai.training.allpairs.purpose.check
python3 -m ai.training.allpairs.purpose.opportunity
```
