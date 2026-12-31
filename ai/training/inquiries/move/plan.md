# Can we find the answer by observing a change of order?

A made-up example has three English rows.

```text
Question    Who was the captain of Serena ?
Passage     The captain of Serena was Aria York .
Answer      Aria York
```

First observe the two Collections `was` and `the captain of Serena`. They occur
in the opposite order in the passage. Read the answer as another row of text.
Its two Masses also occur together in the passage, right after `was`. Now see a
fresh question `Who was the instructor of the Owls ?` and a passage
`The instructor of the Owls was Perry Fox .`. Take the two Collections occupying
the corresponding positions and use them as new origins. If their order changes
the same way and we follow the example, what should we write? Which of these
steps still works if there are other candidates in the passage?

This is a test of [alignment by Mass](../../../symbols.md#alignment-by-mass),
[alignment of Collections](../../../symbols.md#alignment-of-collections) and
[combining observations relative to multiple origins](../../../symbols.md#4-combining-the-matrices).
The paper asks which positions a symbol can occupy. We ask the same question
about an entire answer, relative to two Collections corresponding across rows.
To identify **the** answer will require more than finding **an** answer-shaped
Collection. An exchange of occupants can preserve Mobility and change Meaning.

This plan precedes the writing and measurement on the natural questions. Use the
[shared protocol](../schema.md). Each request supplies exactly a question and a
passage. During training only, also observe the answer as an ordinary row. The
writer sees no labels, answer boundaries in passages, other requests for this
passage, article identifiers, dictionaries or supplied grammatical rules. It
writes a Collection of positions from the supplied passage, stopping after the
last chosen position, or abstains. It can never write an answer with a spelling
absent from the passage.

## Align two Collections

Fold case, retaining word boundaries, punctuation, numbers and repeated
occurrences. Keep original case when writing. Find every maximal uninterrupted
run of identical Masses between the question Q and the passage P. A run can be
one position. Maximal means that this particular pair of runs cannot be extended
by even one matching position on either side.

Take every two runs A and B disjoint in both rows, A before B in Q. Require
different complete spellings of A and B. Any ordering is allowed in P. In
training, find **every** contiguous occurrence of the answer F by Mass. Require
F disjoint from A and B in P. Repeated answers and alternative matches of the
two runs can yield many observations from one demonstration.

Count the gaps from Start to A, A to B, B to End in Q. Count both gaps between
adjacent Collections among A, B and F in P. Gaps have width zero when the
Collections touch. Keep training observations with at most 12 intervening Masses
in total in the two P gaps. This locality restriction is an experimental choice
to limit the number of coincidences at distant positions. It places no cap on
the length of any Collection. The whole paragraph is available.

## Use those observations on another question

Find A and B anew in the two received rows. Keep the Q gaps exactly the same
sizes as in a training observation. Require that the change of order from Q to P
is the same. Denote the **first** of A and B in P by L and the later by R.
Transfer F with the observed width and both P gap sizes u and v. Measure from
the edges of the Collections, so the widths of A and B can change.

| Order in P | Condition on the visible gap h from L to R | Proposed F                    |
| ---------- | ------------------------------------------ | ----------------------------- |
| F L R      | h = v                                      | Leave u positions up to L     |
| L F R      | h = u + width(F) + v                       | Leave u after L and v up to R |
| L R F      | h = u                                      | Leave v positions after R     |

Discard a proposal that would leave the paragraph. The **cross** writer allows
both kinds of order. The name does not require that every chosen observation
crosses.

Choose among all proposals in the following order. Use only observations of the
two visible rows and the training example. Never compare F with the withheld
answer.

1. Most positions accounted for in Q. Count all positions of A and B in this
   request, plus all literal agreements between the new and example questions at
   corresponding positions of the three gaps.
2. Fewest disagreements when comparing the observed positions of the two P gaps
   with the proposed ones. Compare Masses in corresponding columns.
3. Most matching immediate neighbors of F between the two passages. Check left
   and right separately, including Start and End. If the neighbor is part of an
   anchor, use the actual Mass occupying that position.
4. Greatest total width of A and B in the request.
5. Among proposals still tied, most **distinct training passages** supporting
   this exact interval in P. An example with several alignments and a passage
   with several questions can each contribute at most once per interval.
6. Earliest position in the passage, then shortest width. For an example of a
   supporting observation retain the first encountered at the best score for
   that interval.

The priority order, scope of each comparison and tie rules are choices for this
test. The writer uses only relative positions, agreement on Mass and counts of
recorded observations.

## What would show that direction mattered?

The main outcome is exact folded whole answers, including the choice of where to
stop, among **all** answerable questions. Include silences as misses. Compare
cross to **same**, which requires A before B in both passages and the question.
This tests the value of admitting changes of order, including the value of
increased coverage. Compare them again where both issued a reply and where they
gave different replies. Report answers recovered and spoiled, article signs,
first position and rates of writing on both answerable and unsupported prompts.

- **changed** permits only crossings. **ignored** admits either source order at
  a fixed target, preserving the P positions of L and R. **flipped** uses only
  the opposite order in training. **mirror** reverses the complete geometry of P
  in training, including order, gaps, their contents and the two neighbors of F.
  Keep Q fixed.
- Compare both directions on **one fixed A, B pair per request**. Consider only
  pairs with at least one applicable observation of each direction. Prefer most
  held-out words in A and B, shortest P gap and then the earliest A and B in Q
  and P. For this pair only, keep the same number of eligible training passages
  in each direction. Take the first n distinct passage ordinals per direction
  where n is the smaller available count, and separately take the last n.
  Compare **balanced** against **balanced_flipped**, and their last-n controls.
  In a stricter check require the two runs each to occur once in Q and once in
  P. A different ordering of such runs is physically unambiguous. These controls
  equalize passage opportunities. There can still be different numbers of
  distinct placements.
- **positions** ignores agreements outside of A and B in Q and all the Masses in
  the P gaps and at the two edges of F. Preserve the order and distances. This
  favors greater total anchor width and shorter P gaps. **literal** requires the
  exact A and B spellings of the source example too.
- **stretch** also allows the middle F to occupy a different width, retaining
  the two gaps up to its neighbors and requiring positive width. The other two
  orders retain their original width. **before** and **after** shift cross's
  chosen F one position in each direction, abstaining at a paragraph boundary.
  **shuffle** cycles the distinct answer rows within each training passage in
  order of first observation before forming any placements. A passage with only
  one distinct answer stays unchanged. Measure how much evidence this preserves.

Keep which **physical** order, best score, interval, witness and alternative
counts supported each reply. Distinguish recoveries using new answer spellings
and new answers absent as a complete sequence from training. Show whether a
complete F was already supplied in Q. Investigate movement across two questions
about the same passage with common Masses in a different order. Preserve cases
with ambiguous placement of those Masses separately. Compare with the
[independent positions study](../positions/) after both sets of replies are
sealed. Include concrete successes, losses and cases where getting the beginning
right did not give the right ending. Keep experiment and evaluation source fixed
before opening the shared later samples.
