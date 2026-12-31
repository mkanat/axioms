# Decisions for a new beginning

Given a complete utterance and the first two words of a differently worded one,
try to finish the second utterance so that it conveys the first. Give one ending
of any length without seeing alternatives, the length of the missing interval,
the link type or its ID. This is **conditional generation**. The first utterance
places strong constraints on what the continuation can say.

## Data and outcomes

Use the [English components](../../corpus/tatoeba.md) and only the training text
for discovery. Remove every component used in the earlier
[whole-utterance comparisons](../README.md), including distractors and all five
test samplings. Pick at most one directed question per remaining component
within each panel at each prefix width. Order possible source ID and prefix
pairs by the fixed digest in [panel.py](panel.py). Both beginnings must consist
of tokens starting with letters or digits and differ in at least one place. At
least one lexical token must remain in the target. Accept all matching linked
endings for the chosen source and prefix within that panel.

- Score direct English links separately from indirect pairs corroborated by at
  least two languages. Components can recur across panels or widths. Do not
  pool.
- The primary result is the **entire suffix** for the two-word beginning under
  the `start` rule. Require all words in order and all punctuation through End.
  Fold case everywhere. Count the first token separately and the first three
  when at least three are missing from every reference. Check prefixes of one
  and three words. These change which utterances qualify.
- Separate exact copying after the given width, a different cut, and cases where
  no suffix of the source suffices. In particular report cases where **every**
  reference requires some hidden lexical Mass absent from **both** inputs. Split
  those by one, two or more missing lexical positions of this kind and check
  cases without apostrophes anywhere. More than two such words are out of reach
  for this rule.
- Hold the beginning fixed while changing the first utterance. Pair questions
  greedily in digest order requiring distinct, unambiguous first hidden tokens.
  Count pairs with both correct first tokens, both crossed, identical predicted
  first tokens and both entire continuations correct. Repeat where even the
  first hidden word must be newly supplied. This second subset may be small.
- [Audit](audit.py) links and possible verbatim recapture. For the cases needing
  a new word, remove any source or reference within one contiguous replacement
  of zero to two tokens per side of a training text. Separately exclude rows of
  the largest contributor. Measure concentration by the changed interval after
  matching literal edges to the lowest-ID reference. Give each distinct ordered
  interval exchange equal weight as a check on repeated forms.

## Frozen proposal

1. Start with the
   [unlinked exchanges and optional intervals](../../rephrase/methods.md)
   learned from positions in training rows. Compare the two visible beginnings,
   accepting exact matches. At a disagreement try all witnessed exchanges that
   match the supplied words. Allow insertions and deletions only between two
   immediate neighbors seen with that change. Recur while there is unexplained
   visible text, up to three changes. Complete a Collection that crosses into
   hidden positions, then copy the rest of the source. Choose by the smallest
   coverage across the changes, then by the smallest shared frame count. Where
   an optional interval competes, compare the minimum local support first.
2. Test adjacent Collections in either order in otherwise equal training rows.
   Override the above when both Collections have exchanged places at **Start**
   in training and the new ordering fits the prompt. Prefer the most witnessed
   movement. Earlier trials moving words away from Start harmed three-word
   completions on development. Restricting this part to Start gave gains at all
   three widths. Retain the other variants for comparison.
3. Compare literal copying at the same cut and at a cut realigned by the longest
   matching end of the prefix. The latter is the fallback if discovery gives no
   applicable change. Compare letter agreement after breaking up the inventory
   of learned pairs, and alternative ways of using the same witnesses. Check the
   most frequent following token at this exact position after the visible
   beginning in training, with the first utterance withheld.

Development choices used many trials, including local, global and movement
variants. With two visible words the final proposal got 1,143 of 1,419 direct
and 727 of 1,584 indirect endings on development. With a new Mass required that
fell to 175 of 319 and 87 of 731. No test completion labels were inspected to
select the method. This record has no external time stamp.

## Independent probes and readings

Two separate agent sessions authored 20 pairs each. Each pair shares one
two-word beginning, with different required next words, a new word in the tail
and incompatible continuations. One panel allows contractions and unusual names.
The other excludes apostrophes. Save proposals before opening either key. The
SHA-256 values of the sealed keys, fern then grace, are

```text
6bf450e00666767a40827732e87771215474b636738d14504e02db436d4c512c
d187f34ab1d6fb546735cd4bd1a2a8aa99d2f494effedf8a57582397ae39b4de
```

Use [review.py](review.py) to sample 30 direct and 30 indirect questions without
replacement across each of three successive draws. First take any, then require
a new Mass, then require a new Mass and exclude apostrophes. Retain all if fewer
than 30 remain. Also include every authored question. Two independent agent
sessions read source and proposed utterance in shuffled order, with opaque IDs.
Another two read the same sources paired with the lowest-ID reference for
Tatoeba or with the **other proposed continuation** for each authored pair.
Withhold method and provenance. Require both readers to endorse natural,
complete English and separately both to say that it conveys the original. These
are model judgments, useful for finding failures and checking the quality of the
references. They supply no training evidence.
