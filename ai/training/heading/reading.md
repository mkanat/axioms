# Reading in both directions

How much does recovering an exact Mass say about Meaning? We used two tests.
First ask readers whether an opening fits a proposed heading even when the
author chose different words. Then see whether an observed opening can recover
its heading and whether that heading helps write another one.

## Does it fit the author's next paragraph?

We masked the methods on [disagreements](plan.md) between the previous-line rule
and the combined rule. Require an available prior origin, nonempty proposals,
and a lead and long paragraph that pass the
[no-repeat check](../corpus/articles/positions.md). Among 32,508 eligible first
places there were 18,315 such disagreements. Of 48,484 later places meeting the
prior and overlap criteria, four lacked a reply from at least one method. The
remaining 48,480 included 18,135 disagreements. Take 64 of each, all on
different pages, by a fixed digest order. The author, previous-line rule,
combined rule and rotated lead supply one heading each.

Readers saw the first 32 tokens of the lead, one proposed heading, and up to 72
tokens of the author's long paragraph. The writer had never seen those following
words. The [rubric](rubric.md) distinguished specific fit, broad fit, poor fit
and insufficient evidence. We used two rounds of ten fresh agent sessions. No
reader saw multiple variants of a page. Equal text on a page received one pair
of ratings. Across 424 distinct displays the two readings agreed on 397 exact
grades and 416 binary decisions. One display received two abstentions. Any
abstention counts as failing.

| Heading                | Exact of 128 | Both accept, first 64 | Both accept, later 64 | Both accept, all | Both find specific |
| ---------------------- | -----------: | --------------------: | --------------------: | ---------------: | -----------------: |
| Previous line          |            4 |                    35 |                    13 |               48 |                 10 |
| Rotated lead and prior |            4 |                    24 |                    10 |               34 |                 10 |
| Own lead and prior     |           23 |                    43 |                    18 |               61 |                 32 |
| Author                 |          128 |                    62 |                    63 |              125 |                102 |

The combined rule won 33 and lost 20 paired acceptability decisions against the
previous line alone. Among the 101 cases where **neither** matched the author it
won 16 and lost 17. Against the rotation the latter counts were 24 and 10
among 103. Of the combined rule's 105 inexact headings, 38 were acceptable to
both readers and 15 specific. Most of the specificity gain came in the first
position (22 versus 1). Later counts were 10 versus 9.

There is evidence that the lead helps locate a fitting topic. There is little
support here for preferring the combined rule's inexact alternatives over the
previous-line rule's alternatives in general. These are same-family machine
judgments on a selected disagreement sample. They cannot establish a population
rate or the judgment of independent human editors. The [ratings](grades.tsv) and
[pairing procedure](readings.py) are available for replay. Ratings were used
solely to evaluate the fixed proposals.

## Can the following words change the answer?

This [follow-up](feedback-plan.md) uses the same split after the primary test.
Conceal a short paragraph H. Now give the reader six actual words B from its
long follower as well as the prior line X and the article lead. Can it infer H?
Having inferred H, can it write the **next** short paragraph J? J and everything
after B are still hidden.

The [additional training table](mirror.cpp) keeps 9,205,821 columns. The same
two-word Collections used as lead cues are now eligible inside B. For each such
cue count H and J separately, first on its own, then together with X and
together with each lead cue. The heading estimate uses the largest observed
share over all pairs in a column. For J use just the continuing pairs in the
denominator. Keep the same minimum of 16.

The first additional rule reads the strongest of the paired columns involving B,
falling back to B alone, then the original decision. The second lets the
original column compete as well. For J there are two routes. The direct one
reads J from those columns, with the earlier lead-only later column as the
original decision. The other takes the inferred H and asks the original writer
what follows that heading on a page with this lead.

For example, on [Russula ochroleuca](https://en.wikipedia.org/?curid=4243396)
the lead by itself suggested **Description** for H. The author began the section
with `Russula ochroleuca was first noted and`. The Collection `was first` there
together with `the genus` in the lead gave **Taxonomy** on 785 of 1,080
observations. That changed H to the correct answer. From Taxonomy, the next
proposal **Description** was also correct. Reading J directly proposed
**Distribution and habitat**.

There is a reverse failure on
[Ferdinando Fairfax](https://en.wikipedia.org/?curid=5947497). After Early life,
`born in` in the lead gave Career in 549 of 1,788 continuations. The following
words `Fairfax served as a justice of` offered a competing alignment, `as a`
with `Jefferson County`. That gave History in 11 of 16. The stronger share
displaced a correct Career. The next guess then became Geography, and the direct
route got the actual Personal life.

| Evidence                            | H of 124,207 | J through H of 88,642 | J direct of 88,642 | Both H and J through H |
| ----------------------------------- | -----------: | --------------------: | -----------------: | ---------------------: |
| Before seeing B                     |       24,477 |                 8,288 |              5,945 |                  6,310 |
| Paired columns involving B first    |       27,151 |                 8,599 |              8,406 |                  6,434 |
| Let the original column compete too |   **29,279** |             **9,369** |          **8,439** |              **7,217** |
| Same competition with B rotated     |       20,446 |                 7,276 |              5,253 |                  5,527 |

The 88,642 opportunities for J are all pairs with a further pair after them. No
author words from J are used. Results with B supplied are a reading test for H
and a completion test for J. Rotating B preserves X and depth, with 14,483 fixed
among all 124,207 inputs. Where no word of B appeared in H, ignoring case, the
competition got 24,578 of 97,522 Hs versus 20,973 before B. It won 5,980 pages
and lost 1,923 on H overall.

### The apparent advantage for J needs a check

Using the inferred H helped compared with the previous guesses made without B
(1,772 page wins, 737 losses). It also had 930 more hits than reading J directly
from the available columns, but **won fewer pages** in that comparison (2,056
wins, 2,291 losses). The difference depends on how much weight to give long
pages. Repeated table separators alone contributed 479 of those 930 hits.

| Scoring unit for J                                                                           | Before B through H | With B through H | With B directly |
| -------------------------------------------------------------------------------------------- | -----------------: | ---------------: | --------------: |
| All 88,642 places                                                                            |              8,288 |            9,369 |           8,439 |
| One place per page by digest, 24,166                                                         |              2,762 |            3,282 |           3,513 |
| Distinct H and J, both starting with a letter, no repeats of lead or long paragraphs, 70,625 |              4,824 |            5,612 |           5,664 |
| Mean within each page, then across pages                                                     |             11.51% |           13.67% |          14.64% |

On development the corresponding page means were 11.78%, 14.17% and 14.91%.
Among the first opportunities to write J, going through H got 3,565 of 24,166
versus 3,982 directly. Later it got 5,804 of 64,476 versus 4,457. These
[additional checks](balance.py) followed inspection of the aggregate. We would
keep the direct route alongside the recovered heading.

### Give both routes the very same evidence

The full rules have different fallbacks. The direct route can fall back to the
lead, while the route through H can keep information from X. In a
[further check](same.py) require a single matching column involving B with a
candidate for each place and at least 16 actual continuations to J. Use that
very column for both choices. Read J directly or use the proposed H together
with the lead to write J. On the 19,935 of 88,642 cases without such a column,
give both routes the same original continuation from the guess of H before B.
This yields 2,432 hits in either case.

On the remaining **68,707 places**, select one column either by its share
supporting H or by its share supporting J.

| Select column by | J through H | J directly | Both through H | Both directly |
| ---------------- | ----------: | ---------: | -------------: | ------------: |
| Agreement on H   |       6,224 |      6,602 |          4,406 |         4,263 |
| Agreement on J   |       6,414 |      6,963 |          4,406 |         4,321 |

Using H alone without consulting the lead again got 4,745 and 5,001 J hits
respectively. With identical starting evidence, moving through H helped when
**both** answers had to be exact, and cost hits on J alone. Both directions
repeated on development. This is the same distinction seen when
[beginning the long paragraph](body.md).

### What if the writer supplies its own opening?

In a [separate control](revision.py) retain the same training columns and
original decision. Give the writer up to three tokens from different sources
when it reconsiders H. Cues in these three tokens use the training counts from
anywhere in the original six-token interval. In the generated conditions the
tokens come from the visible prompt and training observations alone. In the
supplied conditions they come from the author's paragraph. All 124,207 positions
remain in the score. A repair changes a wrong answer into the exact heading.
Damage changes an exact heading into a wrong one. In the lead control 69 inputs
had fewer than three tokens. The writer gave no triple on 267 prompts from X,
310 from H, and 7,632 from H with the inferred endpoint. Empty openings add no
evidence, so the original answer stands.

| Extra material for reconsidering H     | Changes | Repairs | Damage | H exact | J through H of 88,642 |
| -------------------------------------- | ------: | ------: | -----: | ------: | --------------------: |
| None                                   |       0 |       0 |      0 |  24,477 |                 8,288 |
| First three tokens of lead             |  16,638 |     186 |  1,075 |  23,588 |                 8,111 |
| Three generated from X                 |  20,065 |     605 |  1,898 |  23,184 |                 8,049 |
| Three generated from proposed H        |  13,311 |     267 |  1,116 |  23,628 |                 8,164 |
| Same with [inferred endpoint](body.md) |  18,478 |     737 |  1,620 |  23,594 |                 8,309 |
| Author's first three                   |  26,806 |   4,393 |  1,471 |  27,399 |                 8,908 |
| Author's first six                     |  48,002 |   7,313 |  2,511 |  29,279 |                 9,369 |

On 26,611 cases both the original generated opening from H and the author's
first three words supplied an eligible competing column. There were 7,043 exact
headings before reconsidering. Generated text reduced that to 6,509. Observed
text raised it to 8,182. Development showed the same direction. A proposed
continuation can supply another origin, but treating it as an independent
observation here was costly.

## What if H is genuinely visible?

With H supplied the original writer got J right on 13,855 of 88,642. The most
difficult cases are those where H cannot be one of the 17,006 proposals. We
compared reading a familiar replacement from B, taking a familiar heading that
shares H's first or last word, and retaining H itself as an origin even when it
has very few witnesses. For the latter use the most frequent recognized
successor of H's first occurrence per training page, falling back to the
ordinary writer when none is available. This changes the allowable origins while
leaving allowable answers fixed.

| H in training as a qualifying pair | Places for J | Usual writer with H | Same first or last word | Through inferred H | B directly | Keep every exact origin |
| ---------------------------------- | -----------: | ------------------: | ----------------------: | -----------------: | ---------: | ----------------------: |
| At least 32 pages                  |       54,037 |              13,274 |                  13,274 |              8,875 |      7,759 |                  13,274 |
| 1–31 pages                         |       12,684 |                 301 |                     237 |                237 |        376 |                 **712** |
| No pages                           |       21,921 |                 280 |                     191 |                257 |        304 |                     280 |
| All                                |       88,642 |              13,855 |                  13,702 |              9,369 |      8,439 |                  14,266 |

Even with exactly one training page for H the count rose from 52 to 90 of 2,998.
Across the whole rare group it rose from 2.37% to 5.61%, with 500 page wins and
114 losses. Excluding repetitions of the lead and both long paragraphs leaves
515 versus 233 hits in 10,839 places. The absolute level remains low. In this
corpus a Mass can be worth keeping as an origin even when we have little basis
for proposing it as an answer.
