# Does changing the question change what the writer can place?

Two different questions can ask for the same answer. Two other questions about
the same paragraph can need **different** Collections. In
[Similarity from Symbols](../../../symbols.md#position-vs-mobility), the
paragraph tells us where words are. If those words never move, does a change in
the question tell us which ones belong in the reply? This is a check on the
[open writers](../schema.md) using only answers already issued to individual
questions. It also tests the fidelity of the measurements.

## Keep the inputs apart

Reconstruct each permitted split directly from the Stanford files, independently
of the shared preparation code. Use a character walk for word boundaries and a
separate reconstruction of the article assignment, duplicate removal and
ordering of questions. Check every projected row, its exact capitalization and
punctuation, and the absence of additional fields. Rebuild the visible training
rows from the supplied English examples with answers only. Where a string occurs
more than once, its position and the list of alternative answers are withheld.
Check for title overlap and for identical held-out passages in previous sources,
even when the only differences are case or whitespace. Count a passage once for
a whole paragraph and consider all its questions.

Check the annotated source intervals of the development, reserve and final
partitions **only after** the relevant replies have been sealed. For each raw
annotation distinguish an exact location in the token sequence, characters
cutting through the middle of a Mass, and a match at some other location. Where
several answers are acceptable, keep them all. A writer restricted to whole
Masses in the passage can fail even with the right characters. Check the
unsupported questions and proposed distractors separately.

Verify file digests and lengths. Compare the common scores to independent counts
from the output words. Preserve article signs and paired gains and losses.
Include all questions, and separate decisions to abstain on unsupported
questions. For the ordinary writers, reverse the order of a systematic sample of
prompts, including duplicates, and check the calls with the demonstration rows
and the individual prompts as their only data inputs. Inspect the choices at
training sites separately for the [positions writer](../positions/). An
unchanged result checks sensitivity to these interventions. It cannot establish
the absence of every possible dependency.

## When do the visible rows already occur?

Check every held-out request against the visible demonstration rows for the same
folded question, a shared question run of eight Masses, and a shared passage run
of 32. Keep short examples in the denominator and report them separately where
these checks cannot apply. Count repeated questions and passages within the
evaluation corpus too. A repeated question about a different paragraph is still
a different request. Record how often a writer proposes an answer that occurred
as a demonstration answer, a complete Collection anywhere in a demonstration
passage, or a Collection in its own question. Use an independent check of exact
answer availability in the supplied paragraph, including the effect of case.

## Two answers in the same paragraph

After issuance, take each pair of different folded questions for the same source
paragraph whose sets of accepted folded answers are disjoint and nonempty. For
the primary comparison each question must admit at least one answer occurring as
an uninterrupted Collection in the supplied passage. Keep the unrestricted
population as a check. All such pairs are observations on two independently
written replies. Their other question and both lists of answers were absent
while writing.

- Record how often **both** answers are right. Compare with assigning the same
  two replies to the other questions. Also compare the total number of correct
  replies under the two assignments. Report outcomes for equal replies and for
  changed ones that recover neither answer. The alternative assignment is a
  control on how much the paragraph alone could accomplish. It does not amount
  to a chance level for all possible written replies.
- Keep all pairs. Also take one per paragraph, one per article and a selection
  in which a question can occur only once. Order by the original projected
  question numbers, lowest member first, within each comparison, before reading
  the replies. Report article signs even when many related pairs support one
  result.
- Retain questions containing exactly the same folded Masses with multiplicity.
  Count separately the cases where removing one occurrence from each leaves
  identical multisets and where removing one from the longer alone suffices.
  Compare questions with the same multiset of positions they can match literally
  in the paragraph, counting at most the smaller multiplicity of each Mass. A
  second check keeps the number of these matches fixed even if the Masses
  differ. Count the ones for which both answers would need to start with
  different Masses.
- Test restrictions to answers absent from the demonstrations as answers and as
  Collections anywhere in a passage. For a stricter comparison require one
  distinct folded answer per question, equal length, a single unambiguous
  occurrence of each in the paragraph, disjoint positions and neither complete
  answer repeated in either question.
- For a separate negative check keep questions with **the same** single accepted
  answer. Ask whether the same writer answers both or changes unnecessarily.
  Never count a repeated answer to such questions as evidence of discriminating
  their wordings.

These subsets can be small, overlap, and differ in article and question mix.
Compare the same questions across writers and controls. Use the primary choice
specified by each study. Estimates after development will be checked on the
other released splits under the same definitions. No reference or score supplies
new vocabulary or changes to the writers.
