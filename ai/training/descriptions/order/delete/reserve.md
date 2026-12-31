# More cases with the same two candidates

Only 36 development contrasts in the [natural match](pairs.md) have the two
hidden Masses visible in both paragraphs. This extension was chosen after seeing
those results and inspecting examples. It keeps **all writers fixed**. We know
results on the earlier [order comparison](../), including matched pairs, and the
diagrams and checks on training. We have yet to count these matches on the
larger sample.

## Additional withholding

Reuse the projected fifth of training set aside from the 5,010,254 teaching
observations. Exclude **all** pages of the earlier 1,643 matched contrasts,
since those answers have been inspected. Keep the requirement of two to seven
distinct short spellings without repetitions. Exclude every known entity
appearing more than once in the training partition, as in the original reserve.
Nothing in this exercise changes the shared development or test population. It
is a local contrast within training. Other readers and the earlier corpus audit
had access to these articles.

The projected training reserve already carries verified original ordinals, short
rows and first and last positions of every target word. Make one uniform draw
from sorted distinct short spellings for each remaining eligible page in ordinal
order, using Python 3.13 with seed 83429. Remove this instance from the sorted
input. Record its spelling separately. Use the first prose paragraph from the
original article. Articles with no appearance of the removed word in their own
paragraph can never satisfy the contrast. Count them and leave them out of
matching.

## Contrasts

Apply the [earlier matching rule](pairs.md#selection). Choose only the cases
where both omitted Masses occur in each paragraph. Repeat the selection with
each of those Masses occurring exactly once in each paragraph. Keep the earliest
second article and then the earliest first article for each remaining multiset.
For a sensitivity check retain only the first such contrast for each unordered
pair of **omitted** spellings, with the same priority. This lets us see whether
many different supplied multisets keep giving us the very same distinction.

Once all contrasts are selected, send one ordinary open question for each unique
article selected across the two conditions. Do not supply the alternatives or
group members. Reuse the frozen spelling decisions and the order reader, trained
only on the same 5,010,254 rows. Count both recovered Masses, one or neither.
Count both full descriptions, one or neither. Compare the recorded and swapped
assignment of the proposed words. The main contrast is the broader signed rule
compared to matching literal presence, with absolute distance, reflected signs
and pooled origins as additional controls. Include the cases with no
corresponding literal template separately, even if none exist. Show all totals
so that distinguishing two paragraphs successfully cannot obscure failures to
identify either omitted word.
