# Can we detect a repetition one choice earlier?

In the [development enumeration](../paths/), 35 of 84 original drafts with
repetitions in the random panel could finish without a repetition or loss of
length if changed at the offending step. Allowing a change **one step earlier**
gave 51. It was possible to count those paths because the positions of the
earlier word Collection, the available replies and the writers of those replies
were all known. Can a writer use that information as it goes, without exploring
all future continuations?

This follow-up comes after those development counts, before the corresponding
test. We compare one further use of
[positions relative to a Collection](../../../../../../symbols.md#position-vs-mobility).
An offered reply is given a tentative place after the current prefix. See what
positions the following offers occupy relative to previous sixes **if** that
place were taken. Release the tentative reply when it would require another
repetition or a loss of a full following block, and another current reply would
allow a different continuation. Like the other writing trials this extends the
paper. The choice of sixes and the order of trying offers are experimental.

## Current decision

Use the original visible openings, six positions per step and 36-position cap.
Use the same [ordered eligible offers](../offers.py) as the earlier experiments.
The first choice always stands. A repeat means another occurrence of an
identical six anywhere in the generated continuation, including overlapping
occurrences. The original prompt is excluded. The earliest a new decision can be
affected is after the first six.

First choose the ordinary offer. For **hold**, if that offer contains End,
respect it. Otherwise skip offers that would complete a new repeat if there is
any alternative avoiding that result. If every offer repeats, retain the
ordinary reply. **Never** uses the same test, allowing a repeat that precedes a
proposed End to disqualify that offer as well. An immediate End closes no new
six, so it always stands. Recheck the published never draft and the unchanged
Combined draft at every opening.

## Try the following decision

**Ahead** starts from hold. Try another step only if all these conditions are
met.

- The proposed reply contains six real positions. It would leave no repeat
  anywhere in the continuation and there is room for another full step within
  the cap.
- Ask for the next ballot using exactly the prefix and those proposed words. Its
  ordinary reply would now complete at least one repeat.
- No candidate on that next ballot contains six real positions without
  completing a repeat.

When these conditions hold, try later current offers in order. Choose the first
reply with six real positions that would avoid a repeat now and have at least
one eligible full six avoiding a repeat on its next ballot. **Only choose the
current step.** Reopen on the actual new positions, even when an alternate reply
was available on the hypothetical following ballot. An ordinary End can win
there. With no qualifying alternative, stay with hold. No target length, author
decision or page identifier is supplied.

## Comparisons

- **Strict** starts from never. The other tests are identical to ahead.
- **Commit** starts from ahead. On a successful change it commits both the
  alternative current block and the first eligible nonrepeating full six
  immediately after it. A proposal to end on the hypothetical second step can be
  passed over in this trial.
- **Same trigger** applies the exact warning from ahead. When considering an
  alternate current reply, require any full next six, including one that
  repeats. This controls for testing the availability of six real positions at
  the new placement.
- **Length** only requires a full six on the next ballot. Warn only if **no**
  full six is available there, regardless of repetition, and keep the first
  alternative permitting a full next six. The current offer must still keep the
  text free of repeats. This trial may change drafts without repeats.
- **Repetition** ignores the length of the following reply. Warn only if every
  next offer would repeat. Accept a current alternative if the following step
  has a nonempty reply avoiding repetition, including a proposed End. A silent
  step cannot on its own make a path permissible.

## What counts as a gain

Issue all drafts on all three panels, bind them to their openings, and then read
the author continuations. Preserve the original panels separately. Keep the
primary comparison of ahead against hold and never on original drafts containing
a repeated six. Count both directions of change in completion without
repetition, requiring at least the original real length. Record the
corresponding counts with length released, with the same length and stop, and
over the entire panel. Compare with [the reachable limit](../paths/plan.md) when
a change one step earlier is allowed. Verify that actual successes are
reachable. Length alone can intervene even earlier. Keep its larger bound
separate.

Count early endings, forced repeats, first and later changes, newly triggered
cycles, and paired agreement with the author at six, 12, 24 and 36 positions and
through a shorter End. Preserve the number of alterations after the first
disagreement with the author. A writer may avoid a repetitive passage and pick
an unrelated one or bypass a correct ending. Length and repetition measurements
do not certify quality or correctness.

For context also compare the already-issued signed replies on the same openings.
Store all eligible offers consulted during writing, including provisional
ballots. Before scoring, check every chosen step from those records by
subtracting the number of distinct sixes from the number of positions at which a
six starts. A new copy strictly increases the difference. Verify the changed
cases belong to the earlier reachability tree when the new output is
repeat-free.

Also inspect the single decision **just before** the first repeat in Combined,
with the same earlier words held fixed. Cases where the repeat occurs at the
second step can only change at the repeat, since the first step is protected. In
the remaining cases count how often there is a warning, a different current full
reply without a repeat, any full next reply there, and a repeat-free full next
reply. Record whether controlling the next length alone would also warn, and
whether removing the test for a repeat at the alternative location changes the
chosen words. These comparisons concern the original path only.
