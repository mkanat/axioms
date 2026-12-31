# Which position-based hypotheses have a dictionary witness?

[Similarity from Symbols](../../../symbols.md) says that two Masses can occupy
similar positions even if their Meanings differ. This experiment takes the
existing position decisions as given. We will check for an explicit
lexicographer's statement about **some sense** of the pair. We can ask
separately about actual uses, including those where a transfer produced a new
observed position.

This plan follows earlier inspections of the English corpora, earlier answers,
including the agents' ratings, and the schema of the
[English entries](../../corpus/entries/README.md). It precedes reading any entry
or relation in that file for this study. The earlier authors chose their own
questions and thresholds. Nothing here uses dictionary data to train, rank,
match origins or generate English.

## What counts

Use only exact equality with the already case-folded spellings that the English
experiments supplied. The primary count is a pair with a `synonyms` relation
either way, at entry level or tied to a sense. Both the source entry and the
relation must have empty external source markers. Include near-synonyms under
this heading. A listed target can lack its own entry. Count a pair once
regardless of repeated mentions. Require that the head and the target differ.
Never follow a two-step path through a third word in the primary count.

Record `antonyms` separately even if a pair has both labels. Also count
coordinate terms, hypernyms, hyponyms, instances, troponyms, holonyms or
meronyms as a family, `related` or `derived` as a second family, and `form_of`
or `alt_of` as a third. Categories may overlap. Check synonym evidence in both
directions, explicit sense-level evidence alone, and inclusion of all external
source markers. For directional hypotheses also count head to proposed partner
and the reverse. Check the effect of resolving an inflection once by `form_of`
when there is exactly one distinct other reported target across all raw,
unmarked entries for that spelling. Keep the original form as a possible
reading. Never invent a spelling by affix rules.

A missed pair can mean that either entry is sparse, a word has several uses, the
proposed change fits only one passage, or the words really are unrelated. Report
positive evidence with its denominator. Do not score unmarked pairs as known
semantic mistakes. Check missing headwords separately. Where coverage enters a
comparison it is an evaluation restriction.

## Fixed tests

1. **Four occupiers of a single position.** Use the two-occupant share rule from
   [the earlier prediction study](../../bridges/README.md). Count raw synonyms
   in its 820 preferred pairs from 410 disjoint quartets versus the average of
   the other two assignments. This is the primary comparison. Both sides use
   each word once per assignment. Give wins, losses and ties per quartet as well
   as counts. Repeat for 245 groups whose words are
   [spelled more differently](../../bridges/propose.py) and the 65 answered
   groups among 857 drawn before testing support. Include raw two-occupant
   counts, letter overlap, occurrence counts, signed immediate neighbors in both
   corpora, and reflection. Use the original weaker-member rule and share credit
   equally among winning assignments. Check that each spelling has an entry and,
   more strictly, that all four have a part of speech in common and that each
   has at least one unmarked synonym outside the quartet. Run the availability
   check by itself too, without selecting word senses. Where an anchor has both
   a synonym-only and an antonym-only partner available, ask which one it chose.
2. **Selection and concentration.** Reconstruct all 475,958 eligible sets before
   the disjoint selection. Report lexical support among the 101,835 with a
   definite pairing. Repeat after giving ties equal credit on all sets. Compare
   raw counts and the average assignment. In addition to counting every
   occurrence, count each distinct pair's mean weight for the preferred versus
   the other assignments. Exclude every set involving any of the twenty most
   heavily reused words as a sensitivity check. Tied word counts break in
   spelling order. Results from these overlapping sets are descriptive. The
   original selected groups favor the share rule.
3. **An unrestricted choice of a source.** In the
   [open transfer study](../../meaning/open_transfer.md) each of 3,884 targets
   could take its sources from 4,358 other Masses. Keep the original top three
   including all ties for third and all five matched frequency replacements.
   Report average lexical support per target and the number with any witness.
   Compare the two sides of a frame with matching signed positions separately
   and with equalizing the number of observations. Also consider sources that
   chose the target in return.
4. **Mutual partners.** Use the two halves from
   [the utterance experiment](../../linked/controls.md). Repeat discovery in
   each. Require mutual first place without a tie using two or more shared
   immediate frames having two through eight occupants. Check the complete
   output and restrict to alphabetic spellings with at least three letters. For
   each target with a competitor compare its chosen partner with its strongest
   alternative, splitting ties. Also compare to all exchanges of partners within
   the same frequency band, holding the target and the pool of partners fixed,
   excluding the original and the target itself. Keep both directions in this
   comparison. Check mutual pairs present in both halves and the rate when
   spelling overlap is screened.
5. **New links by pass.** Recreate every pair sharing at least one narrow
   immediate frame under [the recursive procedure](../../reciprocity/README.md)
   in Brown and Books separately. Keep the original run and the version with
   one-eighth overlap. Compare pass 1, pass 2 and later additions individually,
   first by raw counts. Then, within the remaining candidate pool just before
   each step, give competing rules the same quotas. The main recursive test uses
   pass 2 on Brown with no overlap requirement. The comparison of interest is
   with the count of possible fixed origins that does not consult the learned
   partners. Repeat this on Books. Keep both the
   [literal and fixed-origin comparisons](../../reciprocity/scale.md). Match
   occurrence count bands for both words, common immediate left and common
   immediate right neighbor count bands and, after pass 1, the exact number of
   shared narrow frames. Use no later corpus counts. Count bands are 0, 1, 2–3,
   4–7, etc. Preserve the quota within each group, giving fractional credit at
   ties and dropping groups where no choice is possible. Compare uniform
   selection within each group as well. Repeat pass 2 with the original partial
   and strict opportunity checks, and when excluding any of the twenty most
   frequent words among the candidates. Report whether the recursive choice has
   more explicit synonym witnesses than these controls and whether the two
   selections differ much.

## Does the relation transfer to a new use?

Using the frozen 410 assignments, count the earlier independent ratings and
confirmed PG-19 transfers within four kinds of pair. Use explicit raw synonym
only, antonym only, both, and neither. A confirmation requires the new signed
neighbor in two later books. Use both directions. Keep the same donor, its five
or fewer actual offers, and all alternative recipient spellings to measure the
association of these labels with observed transfers. Compare exactly the same
donor and sign for each available category, averaging ties over recipients. Add
a restriction that recipient counts fall in the same power-of-two band in the
first 1,218 books. Check the earlier independent two-reader and four-reader
judgments of preserved meaning separately. These are existing judgments from
agents of the same model family.

The counts of links, successful placements and accepted uses answer different
questions. Interpret differences cautiously when few pairs satisfy both
conditions. Multiple corpora, code paths and samples here share words and
observations. No sum across experiments implies independent trials. Keep later
exploratory work clearly identified.
