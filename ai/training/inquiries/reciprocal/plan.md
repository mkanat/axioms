# Can a proposed answer help write its own question?

The [paper](../../../symbols.md#alignment-by-mobility) asks whether a position
occupied by one Mass can be occupied by another. Try **three rows**. A paragraph
supplies spellings, an answer locates a Collection in that paragraph, and the
question asks for that answer. In training we receive all three, with no marks
on the paragraph. Test two directions separately.

- **Forward.** Given one question and a paragraph, which of two independently
  proposed answers would allow us to write more of the question back? Decide
  without seeing an accepted answer.
- **Backward.** Given the paragraph, a supplied answer and a question opening,
  can we write a question that the answer fits? How much depends on the choice
  of answer? Give each complete proposal back to the first writer and ask which
  question led to the intended answer.

These are new hypotheses about aligning the three rows. They do not follow just
from the definitions of Mass or Mobility. The questioner may omit words or use a
different order, another expression or another Meaning. Recovering words from a
shared paragraph does not require understanding it.

## How to learn a question

Use only the [shared teaching rows](../schema.md). Case-fold Masses for
matching. Keep distinct boundaries at Start and End of a question. Find the
first whole occurrence of the answer in the paragraph. If there is none, use the
spelling row alone. Number positions on either side of the answer by counting
away from the outside edges of this Collection, negative on the left and
positive on the right. Retain up to 24 positions on each side and keep the
answer itself out of those positions. Use the same width at every origin, even
when the answer has several words. All spelling and punctuation positions count.

Build two records for every question. One contains the words in order. In the
other, each question position occupied by a Mass that also appears among those
48 or fewer paragraph positions can be written as a signed position. Choose the
occurrence ending the longest continuous agreement with the question up to and
including the current word, confined to one of the two sides. Break ties by
smaller distance to the answer and then earlier position. Without a match keep
the Mass. This choice sees neither future words nor their number, even in
training.

For example, in `Rosalind saw a red rose.` with answer `Rosalind`, the question
`Who saw a red rose?` can be represented by `Who +1 +2 +3 +4 ?`. In a second
paragraph, `Tane heard a strange cry.`, the same question positions could give
`Who heard a strange cry?`. A question with a new verb can give us the same
ending alignment at `Who +1`. A corresponding question about what Rosalind saw
would have different signed positions. What decides whether the positions should
be copied?

## Count two kinds of agreement

Place the right edge of a visible opening at zero. In each record separately
find the widest consecutive set of shared positions extending left, including
possible Start. Use every training site with that width. A width of zero
supplies no vote. Count the Masses observed at +1 in their original question
rows, including End. Also count the signed positions at +1 from the second
records at those **same sites**. Give one count to a site. Choose each winner by
the most witnesses and then by the first witness in the teaching order.

- For **spelling** use the winning Mass.
- For **placement** use the winning signed position if it has **more** witnesses
  than the winning Mass and the position exists in the new paragraph around the
  proposed answer. Otherwise keep the spelling. Winning requires variation in
  the Masses observed at this position. If all had the same spelling then that
  spelling would have at least as many witnesses.

Our main writer takes the wider of the two matches, preferring the record with
signed positions on a tie. It gives the placement decision at that match. The
control using only the first record and the spelling decision is the literal
question writer. Cross the two choices to distinguish reading the earlier
positions from using a changed spelling. Also try the second record alone. Where
the selected offer is a displacement, try reflecting it, or moving it one
position farther on the same side, falling back to the same spelling vote on
exhaustion. Keep track of whether both placements are possible.

For a further control align the question opening on the paragraph itself without
consulting the answer. Use the word after a longest matching suffix when this
suffix is at least as long as the one in the literal question record. Count all
occurrences with that match and prefer the first on tied votes. Keep the literal
writer elsewhere.

## Make the first decision

Before examining any accepted answer, take the original and runner-up proposals
of the [position writer](../positions/). Its original is the common reference.
Give each proposal its turn as an origin. After every opening of the given
question including Start and its last word, independently predict the next Mass
or End. Use the same number of opportunities for every possible answer to the
same question. Compare the counts of correct decisions, ties retaining the
original. An abstention supplies no correct positions. Preserve an original
abstention and keep the original when it has no runner-up.

The primary comparison is full accepted **answer** spelling with the main writer
against keeping the original. Also count the first Mass, folded agreement,
abstentions, article directions and the repeated words behind any effect.
Preserve both improvements and deteriorations. Include the same exercise with
other records, distances and directions, choosing by counts of shared question
words near the answer, and by answer width. A prediction may depend on an
accidental coincidence such as a question spelling overlapping the returned
answer.

## Supply an answer

Only after the forward ledgers are sealed, make a separate table for backward
trials. Use the first accepted answer of each supported prompt as a literal
input. Omit all location labels. Supply only the text and visible question
prefix to a fresh writer, with none of the alternate answers, other questions,
expected words or lengths. Save outputs before scoring.

- On **every cut**, including the empty and final cut, check one position. The
  primary inverse endpoint is the next real Mass, case-folded. Report End
  separately. Include first cuts per question, article-level totals and whether
  the next Mass can be copied from the paragraph. On identical paragraphs,
  switch supplied answers of different questions while leaving everything else
  intact. Compare the effects on all cuts, and at the last shared initial
  position of the two questions before their continuations differ. Giving the
  very same visible opening two different continuations is a stronger test of
  answer dependence.
- For **free writing**, start after three given words on questions of at least
  three words. Continue from the new words, ending at an elected End, a lack of
  witnesses, or 24 new positions. No actual question length is supplied. Test
  next and complete wording, first three and six where available, repeated
  positions and stopping. Supplement with early and later openings and examples
  starting at the boundary.
- Return complete proposals to the original position writer. When it fails to
  give back the supplied answer, try another question proposed for that same
  cut. Distinguish recovering the answer by including it in the question. A
  return to the same spelling is insufficient to show the words ask a meaningful
  question. Consider independent readings with hidden provenance, including
  failures, for that purpose.

This plan predates scoring on internal development. Inspecting training rows
informed it. Keep decisions prompted by development separate, freeze all code
and reporting choices before the reserve and final cohorts, and score those as
separate trials. They share an annotation procedure and topic with the teaching
data. No training paragraphs or dictionary from elsewhere enter the main
procedure.
