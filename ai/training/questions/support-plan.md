# Can two discoveries correct each other?

After the [insertion test](insertions.md) we examined the training evidence and
the available unused groups. We knew the errors on `like` and saw the following
contrasts. We had no writing judgments on the new groups.

- `really` and `still` appeared in 645 and 627 question insertions and in 29 and
  14 earlier spelling contrasts. These two highly implausible spelling
  correspondences had survived the reciprocal check.
- `like` had three question insertion witnesses and 373 observations in retained
  spelling contrasts. Skipping it spoiled 31 of the earlier statements
  reconstructed from questions.
- Going beyond the 32 candidates of the previous study gives additional spelling
  conflicts, including `want`, `eat`, `go`, `got` and `found`. In contrast
  `usually` and `almost` each have support from only two initial words, but 124
  and 300 training statements also occur without them in the same opening.

## Two checks

1. Keep all 278 words inserted after a known opening in questions, even with one
   witness, except the separately learned expansion. For each Mass Z count the
   number Q of question insertions (`H A B ?` and `H A Z B ?`) and the number S
   of statement insertions (`A B .` and `A Z B .`). Require either at least
   three distinct H or S of at least three.
2. Count the prior movement witnesses for Z as a mover and the witnesses to
   changes with Z as either spelling, using the retained reciprocal
   correspondences after realignment and checking. Keep only those Z with Q
   **greater** than this competing count. Use the original Q here to avoid
   crediting a general change of meaning in a statement as evidence that a
   question permits the insertion.

We compare the previous 11 and 32 candidates, all candidates, either check
alone, both together, the second check just on the previous 32, each kind of
competing evidence omitted, excluding on any competing evidence, and no removal
at all. The primary rule (`combined`) uses both checks. No other decision in the
previous writer changes.

## Sample and comparison

Use remaining Tatoeba **development** groups. As before keep one winner per
group. Remove groups from previous writing samples and use only opportunities
after a learned opening A and before a nonempty tail. For questions, begin only
with the learned insertion and spelling heads.

- Take all 1,060 available questions with one of the 278 insertions. Take 60
  other questions with room at such a site.
- For statements, divide the pool by the first qualifying site from the shortest
  possible A. Take 280 each with support from at least three H, exactly two,
  just one and retained by both checks, and just one and rejected by the checks.
  Report the separate pool and sample sizes, as raw totals reflect intentional
  enrichment for rare cases.
- Use `questions/support/` before each ID in the usual digest ranking, then mix
  arms in batches of 80 with hidden IDs. Two AI writers per item follow the
  [same instructions](guidelines.txt).
- Score exact against both agreeing, separately against each writer, and record
  abstentions. Compare changes against the 32-candidate procedure. Report
  generalization to the previously untested inventory with only one or two H.
  Check contributors and repetition of original and shortened inputs. All words
  are learned. Conditioning the sample on the training evidence and examining
  previous errors make this an experiment in those contexts, not a new estimate
  of performance on English as a whole.

## Clarifications after freezing the predictions

"All words are learned" refers to the inventory of candidates and the roles
assigned to them. The writer can also copy novel words from an input.

The first run inadvertently required the shorter statement to allow two words
after a known opening. For a multiword A without a shorter known opening, this
missed three occurrences with a single-word B. Restoring the intended nonempty B
raised S for `finally` from 118 to 120 and for `never` from 772 to 773.
Rebuilding left all sampled IDs, reading sheets and 24,640 prediction strings
byte-for-byte unchanged. The corrected counts are in
[evidence.tsv](evidence.tsv).
