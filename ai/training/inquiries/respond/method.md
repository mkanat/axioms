# How the replies are chosen

This supplements the [plan](plan.md). It describes the bare writer whose
developmental answers are already sealed, and sets out the statement and
reciprocal comparisons before generating those answers. No answer scores are
available here yet.

## One missing interval

Write `H X Y` for the question without its last mark. X may carry the entire
body after H when no Y is used. For each eligible [arrangement](forms.py), keep
the literal gap words of the training form. Write `L A R` for the resulting
statement, excluding its closing mark. L or R may be empty, never both. The
writer does not know A yet. Allow a nonempty A of any attested training answer
length, bounded by the learned end of the row. Use the
[same paragraph](place.py) for every test.

Require the resulting whole `L A R` to occur contiguously in the supplied
paragraph. Try every such occurrence, including overlaps. Rank choices in this
order.

1. More fixed positions, counting H plus the literal gap words supplied by the
   arrangement.
2. At least one supporting example where `L A R` was the whole row, then more
   supporting paragraphs, then more whole rows.
3. If only one end of A is fixed by an adjacent Collection, compare the exposed
   outer positions of A across **all training answer occurrences**. For an
   exposed left end, count the spelling immediately to the left, including
   Start. For an exposed right end, count the next spelling, including End.
   These are separate observations. If both ends are fixed by intact
   Collections, use just the number of training answers of the proposed length.
4. More training answers of that length, then earlier start of A, then shorter
   A. Final ties go to the first enumerated, with increasing H width, lexical
   arrangement order (A, X and Y numbered 0, 1 and 2), then increasing X width.

`place` supplies the paragraph's **actual words and case** at A. `short`
replaces the third step by preferring shorter A. `usual` uses the training
length count alone at that step. `single` permits only intact X. `complete`
requires whole-row support. `side` strips the gaps from intact X forms.
`reversed` reverses the order of whole Collections, leaving the gaps at their
original ordinals. `carry` extends the ordinary choice at any unfixed end to the
nearest row boundary. The latter may return a previously unobserved length. All
writers may decline to answer.

## Statement

This trial starts with a separate [position writer](../positions/) returning A.
Require one occurrence of A in P. For each occurrence and arrangement compare
the two sides of `L A R` with P at the proposed **offsets from A**. Count
contiguous matches extending left from the start of A and right from its end,
adding their lengths. Also count every matching position on both sides,
irrespective of gaps. Stop at the learned paragraph mark. Give at most one point
per matched position in either count. The answer itself receives no points.

Use the following priority for `arrange`.

1. At least one whole-row witness to the arrangement.
2. More continuous agreement, then more total agreement.
3. Longer literal H, more whole-row witnesses, more total witnesses. The first
   enumeration wins a remaining tie.

Try the chosen arrangement on the **new** question and answer without requiring
the whole reply to occur in P. Keep the case of Collections from this question
and answer. Gap words are case-folded. Capitalize the first character if most
witnesses started with a capital at that position, retaining any capital already
there. Add the observed final Mass. Keep failures to place A as abstentions.

- `source` copies to row boundaries around the occurrence of A with the most
  question words in the same row, counted with multiplicity up to the counts in
  Q. Break ties in favor of earlier rows. This presents the passage itself,
  which can contain unrelated or dependent statements.
- `one` uses one intact question body. `head` uses the main ordering without
  step 2. `loose` uses it without step 1. `reverse` takes the **same chosen**
  question parts as `arrange` and reverses the block order, holding gap words
  fixed. The proposed short answer remains the same in all these trials.
- `bare` gives just A. When the statement is missing, a separate check permits
  `source` or `bare` as fallback. Any success from this exception is counted
  separately.

## Changing the short answer

The [position writer](../positions/) also supplies its second distinct
suggestion B (which might be empty). When both A and B are nonempty and we have
a plan, take whichever permits stronger alignment. Compare the **pair of
agreement counts** at the winning arrangement, contiguous first, total second.
On a tie or when either A or B is missing, retain A. Keep a companion test in
which A determines the arrangement and B competes under that very arrangement.
Reversing the role of A and B as the provider of the arrangement is another
control.

The following controls independently reselect the arrangement at each proposed
answer.

- Move the measuring origin one to the right or left, keeping L and R and the
  answer width.
- Exchange the two directions around A, measuring the nearest leftward position
  against the nearest rightward one, and so on.
- Erase the order of the Masses among the same visible positions on both sides
  of A. Count multiset matches in that span regardless of direction.
- Keep A, or always change to B when B is offered.

Compare emitted **words**, first position, complete answer, paired gains and
losses, unsupported requests, repeated answers and the number of contributing
articles. This test cannot correct either proposal when neither candidate
matches. Include the whole population and the answerable subset. An answer may
have several wordings. There is no evaluation-time rephrasing, clipping or
replacement of proposals.
