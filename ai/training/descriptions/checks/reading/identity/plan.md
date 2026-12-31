# Does the wording distinguish two similar subjects?

The [single-paragraph readings](../plan.md) allow a description like “river” to
receive full marks. Two nearby rivers might each be described that way. A second
exercise asks what a writer can say about one subject that a reader would reject
for the other. It tests an additional implication of
[Similarity from Symbols](../../../../../symbols.md). Two Masses can have
matching neighbors and still supply different information about the subject.

## Two contrasts for one position

Start with the same split, same first paragraphs and same published short
descriptions. Exclude all pages and control donors in the single-paragraph
readings. Exclude their known entities and case-folded paragraphs too. In the
fixed hash order `independent` keep at most one occurrence per known entity and
per remaining case-folded paragraph. Require both paragraph and description.
These exclusions are the only link with the first exercise.

Take descriptions of two or more positions in which one alphabetic token can
vary and all the other positions are identical. Call that pattern a frame. An
example is “river in ____”. Exclude a varying word that is also in a fixed
position. Take two articles with different words X and Y in that gap. Each fixed
token must be present in both paragraphs or absent from both. In addition, find
one alphabetic word in each paragraph absent from the other, with matching
immediate left and right neighbors in the paragraphs. Require at least four
successive agreements in total outward from the gap. Start and End each count
once if reached at the same step. Count all positions in the common flanks,
including punctuation.

Use two different conditions for that contrast.

- **Visible.** X and Y themselves occupy those contrasted paragraph positions.
  Each article shows its own word and lacks the other one.
- **Absent.** Neither X nor Y appears anywhere in either paragraph. The two
  paragraphs still have a contrast in a shared position as above. That position
  might be a different fact, an alternate expression of the same fact, or simply
  different names in the two articles.

Use case-folded spelling throughout these comparisons. The published description
therefore shares exactly one more distinct token with its own paragraph in the
visible pair. In the absent pair the counts tie. The
[issuing program](__main__.py) checks this before showing any cards. There is no
such constraint on any output we are assessing.

The [draw](draw.py) processes frames in the fixed `frames` hash order. Take up
to 64 different frames that each yield a visible pair and an absent pair on four
different articles. Use no article twice. Prefer using the very same complete
descriptions in both pairs where possible. Next minimize the sum of the
differences in left and right widths, then the absolute difference in total
widths. Maximize the shorter total and finally the shortest side. Within ties
retain first appearance in the hash-ordered article and position scan, with the
enumeration in `draw.py`. In a second pass take up to 64 new frames that have a
visible pair with at least **six** agreements. Use the longest total match
there, then the longest shorter flank. Label that panel `additional`. Leave the
panel short if fewer qualify.

The quotas and widths were chosen on development data. With six agreements
required everywhere, few frames supported both comparisons. Four gave enough
frames for a separate, narrower exercise at six. Neither the generated
descriptions on the paired articles nor any reading of them is used to choose
between eligible pairs. The single-paragraph sample does reserve articles on the
basis of particular writer answers.

## Reading

Use the seven roles `shared`, `donor`, `repeated`, `selected`, `selected_raw`,
`meaning` and `meaning_raw` from the [first exercise](../plan.md), alongside the
two published descriptions. These are unprompted by any part of the short
description. The writer sees the paragraph it is describing without the other
paragraph. Each reader sees two paragraphs and **one** candidate. Give the same
direct judgments about English form, subject and evidence as in the first
exercise. Form is shared between the two. Read
[each paragraph separately](rubric.md) for support and identification. Both can
pass. Both can fail. No forced choice.

Give each distinct nonempty text within a pair to two fresh agents. One sees the
paragraphs in each order. Each agent sees at most one candidate across all four
articles sharing a frame. Identical texts for the two subjects or several
methods share that pair of readings. Keep their End decisions separate. Use
[distinct hash orders](packets.py) for assignment, orientation and display,
balancing counts and then lengths. Give each reader up to 40 cards. Show no
ordinal, panel, writer, control identity, direction of authorship, completion
flag or other decisions. Use a fresh context and only that packet, the rubric
and the destination for the ratings. Apply the same sealing, validation and
handling of missing responses as for the single-paragraph exercise. This is
evaluation only.

## Scoring

For each subject the description must be complete and both agents must endorse
it with full marks on its own paragraph. For a distinctive answer, **neither**
agent may endorse it for the other subject. The main outcome requires this to
happen **in both directions on the same pair**. Reusing one description for both
subjects can never pass. Keep all pairs in each panel's denominator, including
abstentions and cutoffs.

Score the publisher and each writer separately. Compare `repeated` against
`donor` on the same questions. Also compare `meaning` against `meaning_raw`. In
the absent condition recovering the changed published word would require a
different Mass from the paragraph. Check when neither of a writer's two
proposals matches either published description. Compare to a literal reading
that requires more distinct tokens in common with the intended paragraph than
with its counterpart, ties failing. That last check needs no judgment. It can
favor an incorrect description and reject an accurate paraphrase.

Separate pairs of completed answers by whether zero, one or both point to the
intended subject under that literal rule. A different check requires exact
lexical ties in **both** directions, including when neither proposed description
matches either published one. A tie in the number of different Masses observed
does not exclude more useful information about their order, their frequency or a
repeated part of a word. The absent condition gives this guarantee only on the
two publisher rows.

The [reports](score.py) count endorsements and exclusive endorsements by
article, both directions together by pair, and paired wins and losses. Within
matched frames compare visible against absent. Repeat for subsets with identical
published descriptions, with equal left and right widths, and with both
conditions. Keep matched frames intact when omitting each reader in turn.
Agreements count distinct candidates once, reversing the second presentation
before comparison. Reader totals retain display order to reveal position
preferences.

This is a deliberately selected set of articles about similar subjects. The two
conditions use different subjects. Matching a position and the number of
neighbors does not equate the underlying facts, the number of other clues or how
trustworthy a publisher's description is. Distinguishing the two is a stricter
task than describing either alone. Agreement between agents cannot rule out
shared errors or knowledge imported from elsewhere.

## Rehearsal

Two separate agents read [24 invented contrasts](examples.tsv), each in a
different paragraph order, before the reserved exercise. Columns record the
author's expectations and the two judgments as five digits for form, subject A,
evidence A, subject B and evidence B, restored to the displayed order of that
table. The agents agreed on all five fields on all 24. They called a race
description of a team and a poet description of a band contradictions, where the
author had expected merely unsupported information. We clarified incompatible
kinds, dangling prepositions, unmentioned occupations and bare places in both
rubrics. Practice readings and readers are excluded from the study.
