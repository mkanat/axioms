# What remains when the opening disappears?

The [main search](../../direct.md) uses a hidden version that drops the first
four positions, keeps only lowercase alphabetic words and also excludes every
later occurrence of the four folded spellings. These are distinct changes to
observable [Masses and their positions](../../../../../symbols.md). A shared
word removed in both paragraphs can take away a useful point of alignment.
Removing a competitor's word can instead make the known link easier to find. How
large is the effect of each step?

This is a follow-up to [checks on the original inputs](../README.md). We had
seen the original training, calibration and development inputs and their replay
results. The two additional projections have not yet run. Reuse the fixed
[proposals and judgments](../../plan.md) at every step, both directions, both
title cohorts, same 96-position cutoff and same alternative pools. Use
development and calibration separately. Keep the two final splits closed until
release. Training paragraphs remain alternatives in every run.

## Four views in a fixed order

1. **Visible** uses every token with at least one alphanumeric character,
   folding case for comparisons.
2. **Suffix** drops the first four original positions only. All visible words
   later in the introduction can contribute, including names, numbers, capitals
   and repetitions of the opening.
3. **Lower** also requires an alphabetic, lowercase original spelling. Lowercase
   repetitions of the opening can still contribute.
4. **Hidden** also excludes any recurrence of a folded spelling from the first
   four positions.

Omissions leave original coordinates fixed. Never join an adjacent pair across a
gap. The first and last views are the original results. Prepare the middle views
from the public unpaired files and raw text, reading each edition separately.
Keep all spelling IDs. Record the digests of the new public positions and all
four decision files before opening the scoring keys. Then use the original
evaluator and original known counterparts. The production search always sees
only the two unpaired files.

## What to count

Use **places** as the primary choice and **bag** as the shared-spelling control
on the same proposed pairs. Include all questions and the original **separate**
subset without earlier overlap, a common opening word or even one shared run of
six positions. Report admissions, choices, ties, successes, credit with equal
tie resolution, sole winners, reciprocal choices and the stricter two-origin
approval where it applies. On each transition count the questions gained and
lost, irrespective of other changes. Count an abstention as a miss.

For the primary choice, break each transition down by whose visible words
changed. Use the four disjoint cases of change to neither corresponding
paragraph, the question alone, the linked counterpart alone or both. This
classification uses the known pairing only after sealing. If the choice changes
even though both corresponding paragraphs keep all their words, the difference
must depend on other paragraphs. The count ceiling, rarity, competing paragraphs
and their reverse choices all change together here. Retain the same candidate
universe at each stage and recompute the proposals. Masking may even admit an
origin by reducing its incidence. These comparisons are conditional on this
order of intervention. They cannot isolate names, concepts or the contribution
of a particular spelling by themselves.
