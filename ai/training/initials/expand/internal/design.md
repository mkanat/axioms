# Are there enough ordinary first uses?

The [first experiment](../plan.md) had just 14 different short spellings in each
held-out split for the restricted continuation test on natural first uses with a
later label. We decided to run this follow-up **after** seeing its results. It
is an internal check using articles from the original training set. Those
articles have already influenced the choice of experiment. It provides more
cases under an article split, with no new external holdout.

## Fresh partition

For each 2023 training page hash the UTF-8 text `expand-replay/` followed by the
decimal Wikipedia page ID with SHA-256. Take pages whose first digest byte is
less than 128 as the source. Set the rest aside as the target. No development or
test pages enter. Keep the original extraction of spelling pairs and first-use
positions, which operates one article at a time.

Rebuild the eligibility criterion, every name choice and every position count
from source articles only. To collect independent full-name occurrences search
again with only the case variants in the source's first consistent names. Even
if searching a shared file, only a source-page occurrence can contribute a vote.
Use the [original rules](../plan.md) without changing alignment, permitted
position tests, thresholds, tie order or term width. Use target articles with an
actual first short spelling and a link later in the same article. Apply the
original screen for earlier visible labels. Previously unseen true readings
count as usual.

## Comparisons

Repeat the earlier comparisons of exact names and of open next positions,
including ordinary first uses, subsequent short uses and independent long uses.
Interpret small changes against controls which pool names or rotate the
interpretation. Display alphabetic next tokens also. The code that chooses a
name and a follower receives only the original prompt fields.

Pick one pair per spelling by the original rule of first different references
and different actual followers in digest order. The main comparison is whether
one or both followers fit the **inferred** longer names better under the
original pairing than when crossed. Include ties. Use unlinked long-name pages
and count a placement as witnessed when it occurs at least once. Check the
following controls on those same pairs.

- Use supplied or rotated names in place of inferred ones.
- Look at the preceding position as a direction control. Repeat both directions
  with subsequent short uses from articles containing an explicit link.
- Keep the same long-name occurrences, grouped by the short spelling and exact
  preceding token or Start. Shift each group's observed following tokens by one
  occurrence, wrapping around in source page order and then folded-name order.
  This preserves the number and local placement of witnesses for each name and
  the available followers for each local frame. Report how many occurrences
  actually get a different follower. Names with few observations may have little
  opportunity to change.
- For a coverage check keep only the two-by-two permission tables with exactly
  one permitted token per name and one permitting name per token. The screen is
  unchanged by exchanging the options. Report both original and crossed wins,
  the denominator before screening, and hence coverage.
- Show the subset with both offered followers alphabetic. Also show pairs that
  have identical last three positions, including Start for shorter paragraphs,
  so the ordinary direct rule receives the same local evidence. These are
  subsets of the selected pairs, without replacement.

The purpose is to distinguish an association of full names and their neighbors
from the practical ability to supply the next token given only earlier text.
There is no search for better weights or thresholds.
