# Why did the Brown completions break grammar?

We replayed all 4,908 two-sided test gaps from [Experiment 1](../../README.md).
Both predictions matched the saved choices on every row. We reused the
[grammar judgments](../README.md#follow-up-on-grammar), including automatic
passes for original words. Unclear judgments stay separate. Row numbers start at
one. This retrospective analysis studies the adjacent rule and one matrix level.

## A long match on one side can win against both neighbors

In row 991 the adjacent rule found “This seems like **an** attitude” in training
and wrote “This seems like **an** large order.” Matching three words on the left
beat matching one on each side. The matrix found that two documents agreed on
“like **a** large” and fixed it. Row 17 shows the risk on the right. Training
supplied “to think it **over**” where the sentence continued “take any longer.”
The proposed word finishes a phrase that needed to continue.

We inspected **all** training occurrences voting for the winning word among the
longest adjacent matches. The score adds the uninterrupted lengths on the two
sides. A match to punctuation counts just as a match to a word does.

| Evidence among winning votes                   | Grammatical | Broken | Unclear | Total |
| ---------------------------------------------- | ----------: | -----: | ------: | ----: |
| No adjacent match, global fallback             |           2 |     10 |       1 |    13 |
| Only one side represented                      |       1,461 |  1,374 |      13 | 2,848 |
| Both sides represented, always separately      |         136 |     35 |       0 |   171 |
| At least one occurrence matches both neighbors |       1,584 |    278 |      14 | 1,876 |
| Total                                          |       3,183 |  1,697 |      28 | 4,908 |

One-sided votes account for 81% of broken outputs. This distinction persists at
equal match length. With exactly three matching positions, 104 of 785 outputs
broke grammar when a winning example spanned the gap, compared with 413 of 888
otherwise. The prompts differ in difficulty. We cannot conclude that switching
to a shorter match would correct the difference.

Of those 1,374 errors, **932** had no training occurrence of _any_ eligible word
between those exact neighbors. In **442** at least one word was available there.
In 119 the original word itself occurred between the neighbors and the chosen
word never did. In 89 of those 119 the winner matched more than two positions.
Only 47 of all 1,697 errors involved an original absent from the training
vocabulary.

## Does the word fit both neighbors somewhere in training?

Now include every occurrence of the chosen word, even those that lost the vote.
Exclude exact answers to remove the automatic passes.

| Observed surroundings of the adjacent rule's proposed word | Grammatical | Broken | Unclear |
| ---------------------------------------------------------- | ----------: | -----: | ------: |
| Neither immediate neighbor at its respective position      |           1 |     10 |       1 |
| Left neighbor only                                         |         445 |    459 |       4 |
| Right neighbor only                                        |         380 |    653 |       8 |
| Both separately, never together                            |         280 |    278 |       1 |
| Both in a single occurrence                                |       1,225 |    297 |      14 |

Joint evidence is informative but cannot settle the question. It misses 1,106
grammatical combinations. It also admits the following failures even among the
278 where a winning example spanned the gap.

- **Row 3547.** “What **does** he feed …” supplied “What **does** he expiating?”
  The verb beyond “he” requires a compatible auxiliary.
- **Row 2206.** “trip to **Europe** and” supplied “began to **Europe** and”. The
  word before “to” changes what can follow.
- **Row 3624.** “story of **the** flood” supplied “felt the sweetness of **the**
  flood through him”. A noun use of “flood” displaced the verb in “felt the
  sweetness of pity flood through him”.

These illustrations were selected after inspection. Grammar ratings are
fallible. In row 4118, for example, the surrounding line already appears
damaged. A rejected line need not be broken solely by the insertion.

## What the matrix changed

Of 1,909 matrix failures, 1,376 simply inherited an adjacent fallback and 49
independently selected the same word. The remaining 484 came from changing the
word. Both methods failed on 1,615 gaps, including 190 with different words.

The matrix changed 682 words. Count a repair or loss only when both outputs have
definite grades. The table groups decisions by the particular winning clues,
even if another set of clues led to the same word.

| Immediate neighbors among winning clues | Changes | Repairs | Losses |
| --------------------------------------- | ------: | ------: | -----: |
| Neither                                 |     388 |      18 |    196 |
| One                                     |     273 |      52 |     94 |
| Both                                    |      21 |      11 |      2 |
| Total                                   |     682 |      81 |    292 |

In row 3411, the adjacent answer “She **got** up and went swiftly to the
bedroom” passed. Two documents with “swiftly” at +4 and “the” at +6 both
supplied **the** at zero. One began “The thin man moved swiftly to …”. This gave
“She **the** up”. The matrix checked the selected relationship correctly. The
writer let that agreement override the visible “She” and “up”. In 265 of the 292
losses, just two documents supported the winning clues.

A separate retrospective check asks whether the proposed replacement occurred
between the two neighbors _anywhere_, regardless of which clues selected it.
Among 98 such changes there were 24 repairs and 20 losses. The other 584 changes
yielded 57 repairs and 272 losses. The strongest open question is which
surrounding relationships must remain compatible when transferring a word to a
new position. Requiring the exact surrounding triple in every case would exclude
many successes. Test any new rule on fresh documents.

## What if the proposed word is also an endpoint?

In `A B x C D` the
[paper's midpoint relations](../../../../../symbols.md#forcing-answers-with-collections)
involve `x` three ways. It lies between B and C. It also completes the
Collection (A, x) around B and (x, D) around C. Count one for each ordered
triple observed intact in any training row. Ignore unavailable positions at
boundaries. Each triple can have its own witness. The position arithmetic is
always true. The empirical question is which tokens have occupied those
positions together.

| Change in observed triples from adjacent to one level | Word changes | Repairs | Losses |
| ----------------------------------------------------- | -----------: | ------: | -----: |
| Fewer                                                 |          426 |      27 |    228 |
| Same                                                  |          203 |      32 |     58 |
| More                                                  |           53 |      22 |      6 |

Even when the two answers tied on whether `B x C` occurred, losing support at
neighboring centers accompanied 103 losses versus 21 repairs. Gaining it
accompanied seven repairs versus four losses. The evidence is stronger for
spotting risky changes than for finding improvements.

This is a retrospective comparison of existing proposals on the same Brown data.
The adjacent method already favors consecutive matches. The count is an
experimental choice and does not prove that unseen triples are ungrammatical.
Run `python3 -m ai.training.allpairs.condition.logical.errors.midpoints` after
the replay below. [Calculation](midpoints.py)

## Replay

Start with the
[prepared forecasts and ratings](../README.md#how-to-check-the-results). Run
from the repository root. Use the original C++ definitions up to the main entry
point. The source word ID is used only for diagnostics. No grades enter the
choices.

```sh
d=ai/training/allpairs/condition/logical/errors
z=tmp/symbols/allpairs/condition/logical/errors
m=ai.training.allpairs.condition.logical.errors.audit
mkdir -p "$z"
sed '/^int main(/,$d' "$d/../../cells.cpp" > "$z/engine.hpp"
g++ -std=c++20 -O3 -I"$z" "$d/trace.cpp" -o "$z/trace"
python3 -m "$m" export | "$z/trace" tmp/symbols/allpairs/condition/test/brown.train > "$z/out"
python3 -m "$m"
python3 -m "$m" 17 991 2206 3411 3547 3624 4118
```

[Trace](trace.cpp) · [Join and counts](audit.py). In the printed counts `a` and
`b` are adjacent and one level. Grades 1, 0 and −1 mean grammatical, broken and
unclear. `used` runs from 0 to 3 in the first table's order. `local`, `direct`
and `source` run from 0 to 4 in the second table's order for the adjacent,
direct matrix and recorded words. `bridge` tests whether any eligible word
occurred between the two neighbors. The example command prints the earliest
winning occurrence for each method.
