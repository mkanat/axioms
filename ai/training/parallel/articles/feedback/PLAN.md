# Using the generated continuation as another origin

[Similarity from Symbols](../../../../symbols.md) allows symbols to become
origins for new alignments. When generating a paragraph, what happens if the
next such origin is a word the program itself just wrote?

This supplement follows the [original plan](../PLAN.md). We knew the development
results and the held-out single and multiple donor comparisons from
[history](../history/README.md) before proposing it. The current rules were
specified before measuring feedback, including on development. They do not
change any original comparison. The two studies share openings and articles.

## Procedure

Use the same selected openings with at most 16 earlier paragraphs. Match the
last three written Masses. Take one best cut per matching paragraph in the range
4 through 64 using the [same ranking](../history/donor.py). Each matching cut
offers a complete transfer and a complete copy, in that order. Transfer changes
only repeated intervals between the initial alignments. End is explicit.

1. Group the offered endings by the next position alone, the next six through
   End, or the entire ending. Each earlier paragraph counts once per distinct
   group it supports. Choose by longest matching suffix, most supporting
   paragraphs, most distinct original endings at the same horizon, then visible
   alignment rank. Keep transfer on a remaining tie. Emit the **full** ending
   from the selected source in each static control. The whole-ending vote must
   reproduce the [main complete forecast](../endings.py) on every opening.
2. For each horizon test the same choice again after each written token. Append
   the newly emitted symbol to the visible opening, realign against all the
   earlier rows and take the new winning ending as the remaining plan. When no
   new position matches, keep the rest of the existing plan. The newly generated
   text never becomes a voting row. Never append a token supplied by the
   evaluator.
3. Also try the one-position procedure with only the paragraphs that matched the
   original opening eligible throughout. This isolates the effect of allowing
   the newly written positions to recruit a different row.
4. In two more procedures start with the original whole-ending choice. After
   each token accept a revision only with at least two earlier paragraphs in
   support of the new group and none supporting the planned group at that
   horizon. Test a group of one position and a group of six, respectively.
   Agreement covers just that group. The selected source still supplies a
   complete remaining plan.

Stop at the first End. Realign only while the current opening has at most 64
positions, the same range as the original matches. After that finish the last
available plan through its End, regardless of its length. No spelling has to be
chosen outside the visible article. The principal contrasts are the three
repeated choices versus their static controls, using complete recovery through
End. Compare the two conditional revisions against the static whole-ending
choice. Also compare unrestricted one-position realignment with its restriction
to the initial paragraphs.

## Measures and checks

Make all forecasts without access to the author's continuation. Count exact
recovery of the case-folded ending including punctuation and End. Show the next
position and the next six positions through End separately. Count paired gains
and losses, page-level effects and gains when dropping influential pages as in
the original plan. Require a greater number of improved than worsened articles
and positive net gain under both removals before describing a gain as spread
across articles.

- Report unfiltered and original screened counts. The main feedback screen
  requires the current row and **all** competing earlier paragraphs across any
  of the procedures at any step to pass the original 32-position or whole-row
  overlap exclusion. Every procedure uses the identical denominator.
- Distinguish the first selected cut of each paragraph, at least twelve actual
  positions before End, and endings of at least two alphabetic words absent as a
  contiguous run from all training and visible paragraphs after removing other
  tokens. Check the intersection of the last two restrictions.
- Count how often the final lexical run of at least two words did not even occur
  within any complete proposal from the best initial cut of any matching
  paragraph, and how often such a change exactly recovers the author. Also count
  the stricter case in which the ending received alphabetic words from more than
  one selected source paragraph. Such a contribution records which row was
  selected at emission. A different row can offer the same token.
- Count changed plans and emitted lengths. As a check for accidental repetition
  count answers containing two adjacent identical blocks of three to twelve
  alphabetic words after normalization, also in the author text. Some real
  paragraphs intentionally repeat. This is a diagnostic.

All exact successes on the same article can be dependent. A novel sequence can
still be ungrammatical or factually wrong. We make no use of reader ratings in
this experiment.
