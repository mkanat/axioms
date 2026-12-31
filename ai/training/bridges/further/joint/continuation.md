# From a possible position to the actual next word

The [main comparison](plan.md) asks whether an offered position ever appears in
two further books. A person writing an actual continuation has a different
problem. Given the same beginning, which word comes next? This is a follow-up
after the confirmation counts and some example traces. We know the counts of
occurrences of each offered pair. We have not inspected complete E exposure
counts for these comparisons or the results on two visible words. The main
prediction and selection rules remain fixed.

## First proposed follower

Use only the two main panels and the **reverse** direction. Each of the words
`y` and `z` supplies a list of fresh D followers for the **same** anchor `x`.
The two lists are already matched by D book count, with at most five offers in
each. Walk through every occurrence of `x` in E. Try the **first** matched offer
from each list as the next word. Prefer the largest D book count shared by both
donors and then their first available ranks. Also check how many actual
followers we could cover with each full matched list.

- Keep all positions after `x`, including paragraph endings and punctuation, in
  the total. Count abstentions on anchors without matched offers. Report the
  positions with a proposal and the number of anchors that contributed any
  successes.
- Separately count actual alphabetic followers outside the 1,640 original words
  and this triple that were unseen after `x` in A, B and D. The offers cannot
  recover a follower outside this subset. This is a check on coverage only. The
  observed next word never decides whether to issue a prediction.
- Count the actual occurrences of each offered first choice, including repeat
  appearances within the same book. Check how often each original donor wins by
  anchor, and how much comes from its most repeated successes. Compare the
  assignment by signed B neighbors on the same offers.

## One more visible position

Consider an E prefix ending `w x`. Keep only the same matched D offers as
before. Does a D position with `w y` also have the offered follower in the same
row? Ask separately about `w z`. Require the same visible word or mark `w` and a
shared book count of the original two-word offers from both donors. For this
check it suffices that **one** D example of each offered adjacency has `w`
immediately before it. Never cross paragraph boundaries. If several choices
remain, prefer the largest shared book count, then earliest rank under the
original rule. Abstain when either choice is missing. Compare against using the
single visible word on **these very same prefixes**. A decision uses only A, B,
D and the visible prefix.

## Repetitions across books

The earlier trace showed two books with closely repeating text around
`doubted similar`. As an additional confirmation check, require witnesses in
different halves of E by book count, or require two distinct E books where
**both** the left and right tokens immediately outside the offered adjacency
differ. Keep paragraph boundaries. These requirements can also rule out genuine
uses of a fixed expression. They are sensitivity checks on confirmation,
separate from the exact continuation counts.
