# Is the preferred order obligatory?

This follow-up was designed after inspecting the internal
[replacement results](separate.md). Forcing the return of H before `really` had
improved exact scores on plain movers and destroyed them on addition and
spelling heads. Some earlier placements looked plausible too. The following plan
uses the training alignments and sample counts, before any new written answers
or judgments.

## Form the statements

Use the preceding rule for the expansion X (`not`) and use the same family
choice throughout. Look up the longest previously witnessed shared opening A in
`H A Y T ?`, leaving at least one word in T. The leading insertion by distinct
movers was `really`. Add the remaining one with the greatest raw count
(`still`). In addition to the preceding rule, when Y is one of these observed
insertions or X, and H is a plain mover, put H directly after A. Membership in
the previous set of spelling heads or a leading insertion excludes H from the
extra rule. This is the primary `selected` method.

Compare with the previous result, applying the direct rule to every type of H at
those markers, applying the direct rule at **all** witnessed openings for plain
movers and moving H past one word for plain movers. Also keep the original
output from before learning the separate X.

## New blind writing

- From groups reserved for development, exclude earlier panels. Require an
  initial mover H and a witnessed A followed by another word and nonempty T.
  Take all 276 remaining natural questions where that word is X or one of the
  two insertions. Add 204 of 6,499 with other words by hashed ID. Report each
  kind separately, with all and agreement counts.
- Use `still` in place of `really` for a second
  [controlled intervention](separate-plan.md). Exclude **all** the groups used
  in the first 320 pairs. Select 120 of 161 eligible plain-movement pairs and
  120 of 304 eligible addition or spelling pairs. The underlying questions were
  in the earlier family and replication panels. Both altered questions are new.
  Count only pairs where both outputs match exactly.
- Mix controlled cases with natural ones behind opaque IDs. Give paired prompts
  to different writers. Use the [same task](guidelines.txt) with two blind
  references per item, as before.

## Alternative word order

Before examining the new writer results, take all differing word orders for
`really` on the first intervention, `still` on the second and natural rows on
which the new rule changed the previous output. Include only cases where the two
proposals differ solely by repositioning H and where putting that same H last
creates a third distinct ordering. Use only the cases with H appearing exactly
once in both proposals. Shuffle these three forms and the assignment order
independently for each of two new readers. Use the previous
[reading task](reading.txt). Count grammatical forms and preserved propositions
separately, requiring both readers to accept. The primary question is how often
**both** orders are acceptable, despite scoring differently under exact
comparison. Report these conditional results separately.

**After review.** The presentation code limited the order comparisons to plain
movers. This excludes five otherwise eligible `did` cases in the first
comparison. See the actual denominators in [results](confirm.md).
