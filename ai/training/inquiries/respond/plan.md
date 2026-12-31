# Can writing a statement identify its missing words?

The [paper](../../../symbols.md#alignment-of-collections) tells us to keep track
of both the positions of Collections and the intervals separating them. A
question and an answer can also be treated as two rows aligned to a third. Take
these invented examples.

| Question                       | Answer | Part of a paragraph               |
| ------------------------------ | ------ | --------------------------------- |
| When was the workshop founded? | 1907   | The workshop was founded in 1907. |
| When was a replacement built?  | 1938   | A replacement was built in 1938.  |
| When was the old bridge moved? | 1967   | The old bridge was moved in 1967. |

The first two positions and the last remain fixed in the question. In the
paragraph, two Collections taken intact from the question can surround `was`. A
new interval `in` precedes the answer. All three occupants change. Are those
positions available to another, as yet unseen, Collection? In which question
roles?

## Observation

Take [the shared inquiry materials](../schema.md). Exclude unanswerable examples
from training. Only the words of the paragraph P, question Q and short answer A
are available in training. For writing, only P and Q. Another
[writer](../positions/) supplies two possible short answers from the same
training source in a separate trial.

Count the most common final word or punctuation mark for paragraphs and for
questions separately, deduplicating repeated paragraphs for this count. These
are `.` and `?`. Use them to delimit the shorter rows in this experiment.
Preserve case in rendering the question and answer Collections. Compare by
folded spelling at each position. Do not collapse two positions occupied by the
same spelling.

1. Find all occurrences of A in P. No pointer to the intended one is supplied.
2. Hold fixed the first one through four Masses H of Q. Set aside the learned
   final mark. The remaining **entire** body is one Collection X or split into X
   and Y at any interior boundary. All three Collections X, Y when present, and
   A have positive length.
3. Look for one uninterrupted interval in P containing exactly one selected
   occurrence of each Collection, no overlap and at most three positions in the
   intervening gaps altogether. This permits every order. If X then Y meet with
   no gap, that is already the unsplit case. No alignment may include the
   learned paragraph end mark.
4. Keep H, the order and the **literal words of each gap** as an observed
   arrangement. Count each matching folded paragraph once, using its earliest
   qualifying training example and the first alignment in enumeration order.
   Require at least three distinct paragraphs and at least two different
   observed fillings for **each** Collection. Separately count times the
   interval began and ended with a row, and times its initial Mass began with a
   capital.

We designed this search before seeing its observations. We saw the training
counts and the most supported forms before specifying the following writers. The
68,760 training examples admitted 5,464 with an alignment. Of 9,512 proposed
arrangements, 230 met the support requirement. Some are entirely inside a longer
statement, for example an apposition alone. Calling the arrangement a complete
statement on every future use could therefore be wrong. The thresholds and
rankings here are our experimental choices.

## From Q to A

Apply the arrangements to a fresh question ending in the learned final Mass.
Match H exactly and try all compatible cuts. Recover the positions surrounding
the proposed A. The first writer, `place`, requires all of these positions to
match the paragraph as **one continuous interval** once we have filled A. It is
deliberately selective. Allow any unbroken answer length observed in training,
within the row. Estimate an exposed boundary from the number of training answer
occurrences with the same outside neighbor in that direction. When both flanks
hold the ends in place use the count of that length in training.

Compare counting only answer lengths, always taking the shortest permissible
answer, carrying the whole paragraph row to its boundary, permitting only intact
X placements and reversing the block order. In particular, how many correct
complete A placements would remain if we only knew **which side** of the intact
question body A belonged on? Include abstentions throughout. Rights, wrongs and
cases with no supplied answer all matter. On unanswerable questions, compare the
proposed words with the decoy answer only in scoring.

## From A back to Q and P

Separately use the [position writer](../positions/) to supply the short answer.
Set X, Y and A in the observed arrangement even when the resulting statement
cannot be found verbatim. Add the learned paragraph mark. Favor arrangements
with evidence for both row boundaries. At each occurrence of the proposed A,
count agreements of the other positions **at the required signed offsets**,
measuring from the corresponding edge of A. Prefer close uninterrupted
agreements and keep the strongest observed arrangement for the remaining tie.
Contrast arrangements chosen without looking where A fell, an unsplit exchange,
and exchanging positions of entire Collections. Compare the result with the bare
answer and a whole row copied from the passage containing it. Give the statement
procedure **the same proposed answer** under each of these controls.

A reciprocal trial asks whether a better proposed statement can change which
short answer to use. Present the independent first and second suggestions. Apply
the same arrangement procedure to each. Prefer the stronger positional
agreement, preserving first choice on tied evidence. Compare with refusing ever
to change it, always taking the other answer, shifting the origin, reversing
direction and forgetting where words occur within a nearby span. Count changes
when the two candidate lengths agree and when they differ.

Record beforehand which statements were issued. Evaluate exact short answers and
whether whole generated statements repeated an existing passage interval, merely
dropped a middle part, or required an unseen order or contact between two
Masses. Separately test whether they repeat a training passage. A new order
alone has no implication about Meaning. Short answer exactness cannot judge
whole replies. We plan separate masked readings of whether the text is a
complete statement, whether all its claims follow from the provided passage, and
whether it answers the question. Include wrong short answers, unsupported
questions, and disagreements between readers.

The plan precedes development predictions and scoring. Implementation details,
follow-ups suggested by development and the mask protocol will be recorded
separately and fixed with the steward before opening a reserved split.
