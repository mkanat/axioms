# Use the article only when the column is undecided

This is a second development follow-up. The earlier
[article comparison](follow.md) changed the training rows before the next column
was counted. Its `J-phrase` choice gained 43,210 next positions on development,
but lost 33,416 replies through End. Of those losses, **31,205 net** were at
openings where the first Mass stayed the same. The restriction discarded many
rows that agreed with the chosen Mass and could have provided information about
later positions.

## Question

Can we keep article evidence for the disputed position and then recover all the
evidence for the next position? A first decision changes which rows can inform
the next decision, as in
[Similarity by Column](../../../symbols.md#1-similarity-by-column). Later
positions in a training proposal can also help decide what to put in an earlier
one.

Use exactly the original training panels of 2–256 aligned rows at the widest One
ending, width ≥ 3. Other openings keep their One column reply. Use no target
positions or tests of exposure.

1. Count the first column. Only Masses with the maximum vote are eligible. A
   unique winner is decisive.
2. With a tie, the primary rule keeps End if it is the original earliest winner
   at this column. Otherwise, for each eligible training row find the widest
   contiguous Collection in the proposal that contains this position and occurs
   somewhere in the visible article J. Require at least two real Masses and at
   least one alphabetic Mass. Assign width zero when no such Collection occurs.
3. Keep all rows attaining the greatest width, vote by column, and break ties by
   earliest position in training. Without positive evidence this gives the same
   answer as the original vote on these rows.
4. **Restore every eligible training row with that Mass**. Repeat the same
   procedure on the next column. By construction every chosen position retains
   the strongest available count given the preceding choices.

The main comparison uses J and the End provision in step 2. Test the following
alternatives on the same cuts.

- Let the article override a tied End. At the first position this must reproduce
  the first Mass of the earlier `J-phrase` rule exactly. Check that identity at
  every cut.
- Make the article available only on the first column or only later.
- Replace J by earlier paragraphs E, the visible opening P, the shuffled
  paragraphs S or the unrelated article U, as defined in the
  [main plan](plan.md).
- Require a matching Collection that ends at the disputed position. Or require
  that it starts there. Or allow it to extend into the last five supplied
  positions as well as across the six proposed ones. Only the latter comparison
  can directly align on the actual opening.
- Require the individual Masses to occur anywhere in J, ignoring their order.
  Compare to using only the disputed Mass if alphabetic, with and without
  counting its occurrences.
- Check whether a later uncommon alphabetic Mass in E (under 4,096 training
  occurrences) can break the tie, in isolation and whenever the ordinary
  Collection check has no evidence. This check does not use the current disputed
  Mass itself.

Count every exact horizon and article signs. Compare on the shared opportunities
where both procedures would change the original reply. Separate changes at
different positions, effects in paragraphs screened for long overlap, and
effects remaining where the direct history width rule declined to use J. The
training rows available here are complete. An improvement in this test can come
from choosing among known alternatives only. The [slot experiments](follow.md)
separately test constructing new ones.

## Combining two observations

On development the extended alignment admitted into the prompt (`J.frame`)
gained 121,439 first positions and 8,032 through-End replies. Counting the
article occurrences of the tied alphabetic Mass (`J.count`) gained 137,934 first
positions and 3,284 through-End replies. Both preserve a tied End. These results
motivated two further comparisons.

- First prefer the greater extended alignment. If there is no such alignment in
  any surviving row, prefer the alphabetic Mass with the highest count
  (`J.fallback`).
- Use the same count for every tie in alignment width, including positive ties
  (`J.both`).

In either case, ties remaining after these decisions go to the earlier vote
procedure in step 3. Keep equivalent E, P, S and U tests for the extended
alignment and its combination with count. Also compare E, P, U and training
counts used alone. S preserves E spelling counts exactly. Include a training
count comparison permitting all non-End Masses for a check on restricting counts
to alphabetic words.

## Frequency of punctuation and of words outside the article

On development the training count comparison over all real Masses (`T.any`)
gained 166,173 first positions. The alphabetic count check (`T.count`) gained
107,046. Both use training observations alone. The combined article rule
(`J.both`) gained 172,787. We therefore added a final check of the untested
choices involving punctuation.

Use local counts of **all** real Masses on their own (`J.any`), or resolve ties
on the extended alignment using this count (`J.all`). Substitute the global
training count (`J.global`). Finally take three decisions in order (`J.full`).
Prefer a greater extended alignment, then a higher article count, then a higher
training count. Run this last procedure in E, P, S and U as well. The extension
into the opening still requires one alphabetic Mass among the aligned positions.
All these comparisons keep a tied End if it was the earliest winner here. Supply
the training-only and article choices at exactly the same openings.

## Earlier paragraphs under the stronger training control

After seeing development results for the tied columns and
[marked positions](follow.md), we added a final scoring pass. It uses only
existing replies. `T.any` is a stronger control than the original column ballot
on development. For each of E, P, J, S and U, take the corresponding direct
column reply when the chosen width rule applies. Everywhere else use that
source's `.full` ballot. The direct rule takes precedence even when its answer
happens to agree with the original T proposal.

Compare each of these with `T.any`. Compare J with P to measure the additional
effect of earlier paragraphs. Compare J with E to measure the effect of the
visible opening as a source. Compare E with S and U to check the effects of
displaced or unrelated paragraphs of the same length. Separate cuts where both
direct replies qualified, only one did, or neither did. Where both qualified,
also compare at identical width and number of witnesses. Check that on the first
paragraph E, S and U agree with `T.any`, and J with P.

For J, also compare with its tied vote alone and check how much the strict
`J.elected` placement would add on cuts declined by the direct rule. As a
separate diagnostic, try `J-phrase` where both the direct and tied changes are
absent and this older vote changes the first Mass. Repeat the main contrasts on
doubly screened and interior positions. This exploratory pass does not alter any
writer or selection.
