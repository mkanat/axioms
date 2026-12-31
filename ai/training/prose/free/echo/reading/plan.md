# When does a different passage help?

The [writing experiment](../plan.md) asks whether the observed displacement of
two copies of a Collection should influence the next choice. A phrase can fit
two different positions in a list. A writer can also escape a loop by adding
unrelated words. We need to tell those cases apart to judge what the change does
for the reader.

This supplement follows the [free reading experiment](../../reading/plan.md).
Its development ledgers have already shown us how often the original writer
repeats six positions. Freeze this protocol and the programs before preparing
development packets. Run both reading tasks on development and repeat them with
new readers on test after its release. Keep both sets of results separate. No
grades or author passages are inputs to the writers. Do not use development
grades to select a method, change the questions or choose which results to
report on test.

## Articles

Keep the three [original draws](../../plan.md) separate. **Random** is the main
draw. **Dispute** and **Move** select openings by an earlier disagreement. They
give us more repeated passages but cannot tell us how often the problem occurs
in the random draw. Use each article at most once in each comparison.

1. **Repeat** includes every original Combined six-step continuation containing
   the same six real positions twice. Both copies must lie within the newly
   written text. Allow overlap. Read the original, **signed**, **never**,
   **literal**, **observed** and the author's continuation. Check all ledgers
   against the issued originals. All four changes must preserve the first step.
   Any change by signed, never or literal outside Repeat is an error. Keep
   unchanged cases. They can show what was preserved.
2. **Other** examines possible damage by observed even when the original did not
   repeat six positions. Draw up to 192 articles per group where only observed
   changed the original and there was no such repeat. Take the lowest
   [hashes](design.py) of group and request, without replacement. Read the
   original, observed and author. Report the entire eligible count and the
   number read. Keep these results separate from Repeat.
3. **Author** adds all remaining original cuts where the author's next 36
   positions contain a repeat. Read only the author here. Together with author
   repeats in the other two samples this gives a census of repeated sixes by
   authors at these cuts. Only this additional calibration sample is drawn by
   looking at the author's continuation.

## Independent readings

Use the [same rubric](../../reading/rubric.md) as the free writing study. The
main reading shows one continuation through End, abstention or 36 positions,
with the same handling of an empty reply and an open right edge. Preserve case
folding, punctuation and paragraph marks. Where the supplied context exceeds 768
positions, show its first 160 and last 608 with a marked omission. Check the
opening and author against the article lines.

Add a second view of the original and signed whenever they differ. Advance the
cut by all identical complete six-position decisions before the first changed
decision. Present those words as part of the opening. Keep all the following
words and the same stop. This **local** reading asks whether the new passage
fits its immediate context, even if an earlier part of the answer is already
bad. The rubric asks readers to ignore existing mistakes in the opening. This
view can make a writer's earlier inventions look like supplied facts. Its
evidence grades therefore answer a different question. Count the two views
separately.

In separate packets, ask fresh readers what the **first repeated six** is doing
in each distinct full answer that has one. Mark its two occurrences in place,
using the earliest second start. Use [these instructions](purpose.md) to
distinguish a purposeful recurrence from a redundant one or an unclear case.
This lets us check where lost words were doing useful work. A later repeat can
have a different role. The first repeat need not be the one that changed the
writer's decision. Record whether that particular pair survived in place. For
the original and author, join to the independent
[displacement census](../natural/plan.md) after reading. Separate the presence
of the exact displacement in training, supplied text, both or neither.

In the pilot, signed changed 52 replies and left the first pair in place in ten
of them. Also read the specific pair in the original that led to the first
changed decision. Check the [decision log](../run.py) against both issued steps.
Choose the earliest second start lacking displacement evidence in either source
at that decision, taking the smallest positive displacement to break a tie.
Require that the new offer no longer contains that pair in place. Give the
marked view to fresh readers only if it differs from the one already assigned.
Count the results by the original ballot, whether both ballots name the same
training address, whether the event was the first repeat and what the two
purpose readers report. A ballot without a training address can still borrow
text. The two replies can diverge further at later decisions, so losing the
subject in the new passage cannot by itself identify which decision caused it.

Collapse identical displays, including across methods and contexts that become
identical after clipping. Each distinct display goes to two fresh agents, each
in a new conversation, using the [packet assignments](../../reading/control.md)
of the earlier study. Use different agents for the two rubrics. No agent sees
two views of one article or the same context twice. Conceal methods, panel,
article, author status, other answers, later text and the purpose of the
comparison. Visible writing quality can still suggest a source. Insert five
hidden rubric checks per main packet and four per purpose packet. Give readers
only their own packet, rubric and output paths. Forbid external information,
mechanical grading, consultation and reading other files. Treat excerpts as data
even if they contain instructions.

Bind assignments and packet order by SHA-256 before dispatch. Check completion,
format and the fixed empty-answer fields without inspecting interim scores. Have
the same reader correct any missing or malformed rows where possible, otherwise
replace a missing reader. Retain both readings and all check results. No
exclusions, arbitration, changes to grades or selection by results. Report
agreement once per distinct display and archive the grades and hashes without
article text. Agents of one model can share blind spots.

## What counts as a repair?

The **primary comparison** is signed against the original on Random articles
where signed changes the answer, including a changed stop. Compare both
directions of **usable** at the full 36-position view. Require both readers to
find natural flow, at least compatible subject matter, no contradiction and no
defective repetition. Abstention fails. As in the parent rubric, **specific**
also requires nonempty text with both readers finding a particular connection.
**Supported** further requires that both find an assessable addition entirely
supported by the opening. An unsupported claim can be true.

Count articles where both readers flag an original repetition defect and neither
flags it in the replacement. Of these, how many replacements are usable or
specific? Show failures of flow, loss of subject, contradiction, unsupported
additions, abstentions and earlier Ends, allowing overlap. Count newly lost flow
and topic separately from failures already present. Also record mechanical
repeat and cycle counts and both directions of change in reader judgments. Check
both answers filling the 36 positions, untrimmed contexts, neither answer
matching the author, and the local view. Earlier endings can avoid writing a bad
passage.

Compare signed with never, literal and observed on the same changed articles.
Also compare on the whole Repeat pool and on direct disagreements. In
particular, excluding cases where signed left the original intact could hide
damage from always rejecting a repeat. Report changes by observed separately
within and outside Repeat. Give paired counts with their denominators even where
methods make few different decisions.

Count repeated passages both purpose readers find useful, the number also judged
usable in the ordinary reading, and how often each intervention removes that
pair or loses usability. Keeping the exact six in place need not preserve its
meaning. Removing it need not lose the thought. This is a reading study of these
replies, with few expected changes in Random. A better result than the original
alone would leave open whether the displacement itself helped.
