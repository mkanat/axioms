# Can a different ending still fit?

On 64 held-out articles where the two local proposals differed, both readers
accepted the [agreement](../README.md) answer without repair or visible conflict
on **55**. The corresponding counts were 39 for the strongest single earlier
paragraph, 34 for a whole continuation from training and 61 for the actual
author. Agreement reproduced the author on just 18. Local acceptability and
exact recovery gave quite different totals.

## What each reader saw

Exact recovery credits one author continuation. A different continuation might
also fit. For this separate question, use the
[prespecified selection](../PLAN.md) and [rubric](../RUBRIC.md). Keep
overlap-screened openings where the strongest single donor and the
earlier-paragraph agreement method disagree after case folding. Require a
nonempty whole direct training answer, five lowercase words and at least half
the visible positions alphabetic. Shuffle eligible cuts once, then take one cut
per distinct article until reaching 64. An article with many qualifying cuts has
more chances to enter this sample.

Each packet showed the beginning of one earlier paragraph continuing for up to
twelve positions beyond its aligned cut, the visible opening and just one
possible continuation. All text used the same spacing and case folding. End was
explicit. A six-position snippet could legally stop mid-thought without End.
Readers saw neither the method nor whether a proposal was the author's actual
continuation. We included the latter as a control. Readers were instructed to
judge local flow and clear conflicts visible in the supplied text and to avoid
outside lookup.

Eight fresh **agent readers** worked separately with only their own shuffled
packets and the rubric. Two read each distinct suggestion, and nobody received
another suggestion for that article. When two methods gave identical text, the
same two judgments applied to both. Each method thus received 128 flow judgments
and 128 conflict judgments. These are readings by agents, with possible shared
biases. They cannot establish factual accuracy or general reader preferences. No
judgment went back into a generator or a selection rule.

The pool had 403 openings on 102 pages. No reader received the same displayed
context twice. The original rubric used 2 for a natural continuation, 1 for a
plausible but awkward one and 0 when repair seemed necessary. A separate flag
recorded visible conflict.

## Ratings on the 64 articles

| Source                      | Flow 0 | Flow 1 | Flow 2 | Conflict flags | Both readers 2 and clear | Either reader flagged | Both flagged |
| --------------------------- | -----: | -----: | -----: | -------------: | -----------------------: | --------------------: | -----------: |
| Single earlier paragraph    |     23 |     25 |     80 |             20 |                       39 |                    12 |            8 |
| Earlier paragraph agreement |      5 |     12 |    111 |              2 |                       55 |                     1 |            1 |
| Whole training continuation |     31 |     25 |     72 |             12 |                       34 |                     7 |            5 |
| Author                      |      2 |      3 |    123 |              2 |                       61 |                     1 |            1 |

The first four numeric columns count judgments. The last three count articles.
Across 229 distinct proposals and 458 readings, readers agreed on flow 216
times, on conflict 223 times and on both 213 times. They never gave the same
proposal opposite flow extremes. The eight readers saw between 55 and 60
proposals each. Individual conflict counts ranged from one to nine.

For each article sum the two flow scores for each answer. Count the articles
where the first sum was higher, tied or lower. The final column counts ties due
to identical suggestions. Different people or agents could rate the same text
differently, so ties and differences between methods are both noisy.

| First     | Second | Higher | Tie | Lower | Same text |
| --------- | ------ | -----: | --: | ----: | --------: |
| Agreement | Single |     22 |  39 |     3 |         0 |
| Agreement | Whole  |     27 |  33 |     4 |         4 |
| Agreement | Author |      2 |  54 |     8 |        18 |
| Single    | Whole  |     25 |  25 |    14 |         0 |
| Single    | Author |      1 |  40 |    23 |         3 |
| Whole     | Author |      2 |  32 |    30 |         5 |

## When all three missed

A further comparison **after seeing the results** removes every article where
any of the three procedures reproduced the author. On the remaining 41, both
readers gave 2 with no conflict to 33 agreement proposals, 26 single, 21 whole
and 39 author. The summed flow comparison favored agreement over single on 12,
tied on 27 and favored single on 2. Against whole the corresponding counts were
18, 19 and 4. Against the author they were 1, 33 and 7.

Even on this small selected set there are locally plausible continuations
outside exact recovery. This comparison says little about prompts where the
local methods already agree, about factual reliability or about longer
generations. Six positions often do not expose an error that would become clear
in the next clause.

## Reproduction

Each `r0.tsv` through `r7.tsv` records anonymous ticket number, flow and visible
conflict in that order, one line per assignment. Use the
[replay commands](../REPRODUCE.md#replay-the-readings) to reconstruct the
packets, mapping and scores. The original script [blind.py](../blind.py)
specifies the random seeds, assignment and primary paired comparison.
[The additional check](check.py) verifies every displayed packet against those
assignments, checks the single-article constraint and reports joint agreement
and within-reader distributions. The source text remains in the
[article dataset](../../../corpus/articles/README.md).
