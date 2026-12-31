# Finding an introduction among millions

The [direct search](../direct.md) puts the two English editions in independent
orders. Its alternatives still come from a collection selected to have one
counterpart apiece. What survives when most of the English paragraphs have no
partner in the Simple pile? What happens if the linked paragraph is absent?

## Design before scoring

Use the [November 2023 sources](../../../corpus/simple/plan.md). Run
calibration, development, reserve and test separately. Keep the last two closed
until the code and checks are fixed. The original English training collection
already included calibration and reserve pages. Development and test have a
different exposure history. Report each split on its own.

1. Start with the direct study's two shuffled piles for this split, each
   including paired training. Keep all the Simple rows when counting which
   origins qualify. Query the current Simple rows only. Reproduce their
   membership by applying the same shuffle to a list of training and current
   flags. Discard the ordinals used to construct the mask. No pairing labels
   enter this calculation.
2. Add all eligible introductions from the original English training file. Read
   page IDs and paragraphs in parallel as bytes delimited by ASCII LF. Before
   decoding any paragraph exclude every page in either paired training cohort
   and every ID whose `simple:` assignment is below 15. This excludes the entire
   calibration and reserve allocation, including unpaired pages. Use the first
   field of training metadata only to exclude IDs. Save the retained positions
   and spellings without IDs, titles or item keys. Save whole-opening checksums
   separately for measuring exposure.
3. Use the direct study's visible and hidden projections and all 14 rankings.
   Reuse its spelling list only to translate the added text into the same
   integer alphabet. An absent spelling can match no Simple row. Keep every such
   position as a gap. In all conditions the Simple limit is 64 rows. Prefer the
   least sum of the two actual document counts when comparing rarity. Changing
   the English limit changes the range of that sum.
4. Give the added rows and the original English rows equal standing in ties.
   Shuffle ordinal tickets for all English rows independently of the Simple
   rows. Assign the tickets drawn by the original pile to its already shuffled
   rows in ascending order. This preserves the old ordering within that pile and
   scatters its members uniformly among the new ones. Use the same tickets for
   every expanded run. Keep a count of tied winners and give the linked row
   fractional credit if it shares first place.
5. Commit the choices and their checksums in both projections for each split
   before consulting either pairing key. Use those keys to score every query,
   including blanks, ties and abstentions. Neither the linked alternative nor
   any grouping based on it can select candidates. Verify the original pool's
   scores, choices, ties and proposal counts against the direct search for every
   question and method.

## Contrasts

Run the following conditions for the same Simple questions.

| Condition     | English frequency limit                                           | English alternatives                          |
| ------------- | ----------------------------------------------------------------- | --------------------------------------------- |
| `paired`      | 64, counting only the original pile                               | Original pile                                 |
| `fixed_base`  | 64, counting the expanded pile                                    | Original pile                                 |
| `fixed`       | 64, counting the expanded pile                                    | Expanded pile                                 |
| `scaled_base` | Floor of 64 times expanded English size divided by Simple size    | Original pile                                 |
| `scaled`      | Same as `scaled_base`                                             | Expanded pile                                 |
| `dropout`     | Same formula applied after removing odd original English ordinals | Remaining original rows and all the additions |

The two intermediate comparisons let us distinguish changes in the set and
rarity of shared origins from defeat by an added competitor. All alternatives
share the same admission rule within each condition. As in the direct study,
some rankings additionally require a particular type of evidence.

In `dropout`, remove every other original English row starting at zero-based
ordinal one, before determining frequencies. This choice is made on the
independent English shuffle. Recalculate eligibility and scores. After the seal,
split queries by presence of their linked row. A selected answer on an absent
query is a false positive against the linkage criterion, even if another article
is relevant. For `places` check a unique win, unique wins in both directions,
and the latter with at least two, four and eight qualifying shared origins. The
reverse search compares against all Simple rows, including training. The
two-origin rule is the original strict rule. The others describe how often more
evidence coincides with fewer errors. One word and a pair containing it can both
contribute, so this evidence can be dependent.

## Readout

Report both title cohorts together and separately. Count admission of the linked
target, top ties, correct choices, unilateral wins against the other methods,
abstentions and wins by added alternatives. Compare gains and losses between
conditions on the same questions. Also reuse the direct study's diagnostics,
including different first four positions, absence of a shared six-position
stretch and their conjunction on nonempty distinct openings unseen in paired
training. Additionally check whole introductions against all the added rows
after folding case. Report the unexposed group and the same conjunction
excluding this further overlap.

The question is which English introduction leads to the independently linked
page. Shared spellings, names, phrases or style can suffice. A successful
retrieval does not establish the Meaning of a word. The rankings, thresholds,
limits, omissions and shuffles are choices for this experiment. Its comparisons
of spelling, adjacent pairs and signed positions are taken from
[Similarity from Symbols](../../../../symbols.md).
