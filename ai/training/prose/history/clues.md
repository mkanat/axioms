# Can a later Mass predict an unseen first word?

In [one development comparison](follow.md), an uncommon word observed in earlier
paragraphs E helped choose among proposed continuations even when the first word
itself was absent throughout the visible article. But only 38 of those cases
supplied a rival with similar training frequencies for **both** the first word
and the uncommon word. This last analysis drops the requirement that both later
words be rare. It asks whether the clue survives a stringent comparison with one
other possibility.

The [paper](../../../symbols.md#a-recursive-process-for-learning) asks whether
observations of Mobility can support a hypothesis about Meaning and that
hypothesis in turn can help place another symbol. We test a limited case. Two
different words can equally well occupy the next position in a particular
observed frame. The later words observed with them can suggest a connection with
the rest of this article. If two proposed first words have similar overall
occurrence counts, does the one with a recognizable **later** word better
predict what the author actually wrote?

## Choosing two proposals

Use the original One training panel at width at least three, with two through
256 sites. Require a tie for the strongest +1 support. Within each tied first
word, finish a proposal by the original training column procedure, retaining all
supporters at each position. Order proposals by the **earliest training position
supporting their first word**.

- Keep only alphabetic first words that have never appeared in the earlier
  paragraphs or in the visible opening. They may be very frequent in training.
- Pair two different first words X and Y whose training counts differ at most
  twofold. At one later position k, from +2 through +6, require two different
  alphabetic words A and B with training counts also at most twofold apart.
  Require four distinct spellings.
- The main test uses the first such pair. Inspect k in increasing order, then
  proposals in training order, earlier first word before later. This choice
  ignores the article occurrences of A and B. Now check whether exactly one of A
  and B has occurred in E. If A has, does X beat Y on the same opening? Repeat
  with P, the current paragraph prefix, and U, the unrelated article prefix with
  the same real length as E. S would give the identical answer to E because
  shuffling preserves every individual word count.
- A second check looks for the first such pair with a distinguishing E clue, the
  first with a distinguishing P clue, and likewise for U. Keep at most one
  decision per source and opening in each check. This may give earlier
  paragraphs more chances to find a match. Compare with the main result.

## Comparisons after choosing

The primary question compares the two possible **first** positions. Measure both
directions of the paired decision and concentration across articles. Also report
longer exact continuations and an alternative comparison with unrestricted One,
the training-frequency tiebreak and the full J tiebreak. An advantage in this
two-candidate comparison need not help a writer that could otherwise choose from
all training witnesses.

Check that the direction holds when the favored first word is the less common
one in training, when the favored clue is the less common one, and when both
are. Split by earlier vs later training order, by k, by training support, by
whether the favored clue has fewer than 4,096 occurrences, and by whether the
current prefix contains either clue. Also check competing E and U choices on the
same pair, cases where no other later word distinguishes E membership between
the proposals, the first decision in each article and the overlap screens.
Separate the cases where neither clue occurs anywhere in an author's following
six real positions. This uses the hidden answer only to diagnose whether the
entire clue must recur to make +1 useful. Only spelling, membership and observed
positions enter the choice. These checks use no intended senses, headings or
author labels. A lexical association, a repeated template or an accidental match
can provide the clue.

## What about a writer with more options?

In development, 1,652 of the 77,851 cases with an E clue for the first matched
pair gave the correct first position, compared with 1,282 for the alternative.
But One had 2,029 hits here and the full J tiebreak had 4,708. As a follow-up,
keep the original reply whenever its first Mass falls outside this comparison.
If it chose the less favored alternative, switch to the favored one. Report only
openings where the first Mass belonged to the pair, including cases where it was
already favored. Also look separately where **all** the panel's votes went to
these two Masses.
