# When two answers fit equally well

The [dictionary study](../README.md) found that matching visible Masses at the
same signed offsets from X often paired uses of the same sense. It gave **359
right, 436 tied and 146 wrong** on the screened questions. Can we resolve the
ties with what we know about other Masses able to occupy X's position?

Keep the literal answer whenever it favors one pairing. When it ties, align the
passages on X and remove shared cues. For each passage collect the Masses R
observed in the books in at least one of the required positions relative to the
remaining cues. Exclude all supplied words, including X. Choose the pairing with
greater overlap of these alternatives. This builds on
[aligning by Mobility](../../../../symbols.md#alignment-by-mobility) even when X
has no earlier observations.

## How the question arose

We chose this rule after seeing the original results. On the 436 literal ties,
the inferred alternatives got **256 right**. This raised the overall pairing
score from 61.32% to **65.36%**. But simply matching the same alphabetic Masses
anywhere in each passage on those ties reached 64.72%. Rotating one alternative
set by one rank in exposure order reached 64.19%. The advantage specific to
using the actual alternatives may be smaller than the overall gain.

There is also a two-way choice of next word. The original position check looked
for direct evidence that a visible cue and an offered word could be separated by
the required number of steps. On the 256 ties in 452 screened continuations,
compare the possible replacements of X with Masses observed immediately before
the offer. This scored 54.69% on the ties, with bounds of 48.72–60.65. Using it
after the direct check raised the overall score from 55.97% to 58.63%.

## A separate check

The [follow-up plan](plan.md) specifies a new comparison on existing
[Wikipedia questions](../../../readings/README.md). The four passages are from
four different articles. Two point at one destination and two at another. Link
agreement may identify a person or place, a subject, or an editorial practice.
It is a different external standard from matching numbered dictionary senses.

The book tables are unchanged. All 1,380 central spellings differ from the
earlier dictionary spellings after case folding. Each question contributes once.
We save decisions for all three possible layouts first. Then we open the link
destinations and take the first layout in hash order with one use of each
destination on each side. We check both the whole sample and the subset whose X
never occurred in the training books.

### The advantage over leaving ties unresolved repeated

The literal rule tied on 546 of the 1,380 new questions. These are the decisions
on **just those ties**, with the last column giving the score on **all 1,380**
after using each rule to resolve ties. A tie earns half credit.

| Rule on the 546 ties                         | Right | Tied | Wrong | Score on ties | Overall |
| -------------------------------------------- | ----: | ---: | ----: | ------------: | ------: |
| Leave unresolved                             |     0 |  546 |     0 |        50.00% |  61.81% |
| Inferred alternatives from book positions    |   301 |    2 |   243 |        55.31% |  63.91% |
| Match the same alphabetic words anywhere     |   273 |   58 |   215 |        55.31% |  63.91% |
| Rotate the alternatives by one exposure rank |   280 |    2 |   264 |        51.47% |  62.39% |

Inferred alternatives gained **2.10 percentage points** overall against leaving
ties unresolved, with paired descriptive bounds of 0.45 to 3.75. They gained
1.52 points against rotation (0.51 to 2.53). Yet the actual alternatives and
simple word overlap earned **exactly the same credit**. The former resolved more
ties. They also gave more wrong answers. On all the questions, matching literal
words anywhere as the only rule gave 63.95%. The inferred sets appear useful,
but this test gives no accuracy advantage over that simpler comparison.

With no literal check first, book alternatives scored 55.00%. Reflecting both
passages gave 54.64%. Reflecting one passage and averaging over which one it was
gave 54.86%. The original signed choice beat the one-sided reflection on 48
questions, lost on 46 and drew on 1,286. The direction of each cue added little
here. The corresponding dictionary scores were 56.32%, 56.64% and 57.28%.

The fixed book tables had rows for **20,770 of 26,399** new cue positions
meeting the original exposure limits. Only 72 of the 1,380 central spellings
never occurred in the training books. Of those, 26 had a literal tie. Inferred
alternatives resolved 16 correctly. The overall gain on those 72 spellings was
4.17 points with wide bounds of −2.76 to 11.09. The new passages had no general
six-word overlap screen.

### The continuation gain did not repeat

We kept the layout chosen for the first comparison and looked only at five
positions before X in each passage. The two next words to assign had to be
different and alphabetic. This gave 416 questions, with both offers available in
both directions of the book lookup for **346**. We specified this last set for
the main comparison before scoring.

The direct position check tied on 246 of the 346. The target's own inferred
alternatives resolved 116 of those correctly, 119 incorrectly and left 11 tied.
Overall the score moved from **53.47% to 53.03%**, a change of −0.43 points
(−4.78 to 3.91). Keeping all 416 questions gave 53.61% to 53.73%. Only 16 of the
346 used an X unseen in the books. These gave a change of −12.50 points (−35.31
to 10.31).

Without a first direct check, the target's alternatives alone gave 50.14% on
the 346. Adding the score from its inferred companion gave 48.12%, a change of
−2.02 points (−6.52 to 2.48). Agreement on a linked destination supplied no
reliable improvement for assigning the next word.

See [coverage](tables/coverage.tsv), [rates](tables/rates.tsv),
[paired differences](tables/differences.tsv) and [reproduction](reproduce.md).
Bounds use 1.96 standard errors across central spellings. The sources differ in
genre and task, and the reported comparisons share evidence.
