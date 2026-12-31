# When does an open completion have to repeat?

The [six-position study](../README.md) found a repetition longer than either
short check could see. The
[passage experiment](../../../passages/scale/steps/README.md) compared using two
and three origins throughout generation. Here the starting writer is fixed. Can
we detect a particular endless repetition, then choose a better continuation by
changing the origin **once**?

Set the procedure after a development run. The next two panels have yet to be
read for this study. Use B and its unchanged interval observations. In the
existing digest order take ranks 1,537–1,792 and 1,793–2,048. Apply the
[same screen](survey.py) against B, PG-19 development and test and all earlier
reserved books including exclusions. Other studies can have used these books as
witnesses.

## A repetition with a proof

For every paragraph take all possible prefixes from the fourth token through the
last. Use two overlapping populations.

1. **Sample** the first and every 64th of these prefixes per book. Keep marks
   and unfamiliar spellings. Use
   [Local, Pending plus Now, Joint and Combined](../plan.md) unchanged. A
   writer's input is the final 15 tokens or the entire shorter prefix. Generate
   on the writer's own choices until it writes End, has no witness, repeats a
   whole input or issues 64 tokens.
2. **Visible** takes every prefix ending with a complete recurring Collection C
   from the development sample, in any rotation, for which Joint actually
   repeats C starting at the very next token forever. The [discovery](survey.py)
   retains all development periods through length 15, without reference to
   author continuation. Keep the unsuccessful candidate paths too.

Revisiting the same whole input forces the same next Mass and so the same
subsequent input. Call the number of steps between those visits the period. The
two observations suffice to prove an infinite future. Count overlapping turns of
that same period as one type across rotations. A path still open at 64 is
unresolved.

The [writer](proof.py) can inspect its own choices before showing them. For each
Joint cycle walk back through these choices and the last 16 supplied tokens to
the earliest point where one full period C is already present and the rest of
the output must repeat it. Never alter the supplied text. Let j be the number of
tokens written by then. In the Visible population j is zero. Elsewhere it can be
positive even when the writer already made a mistake. The extra supplied token
allows a preceding Mass for a 15-token C.

## Realign once

The [paper](../../../../symbols.md) allows a Collection to act as an origin. For
each proposed origin take its +1 column over exact occurrences within individual
B paragraphs. The most frequent Mass must have support in two books with at
least eight occurrences of the origin. Resolve ties in the original B order, End
first. We do not suppress C's own continuation as a candidate. Compare all of
the following against unchanged Joint on the same prompts.

- **Refuse** declines to supply anything after j. **End** declares the paragraph
  over there, even without an observed End at +1.
- **Cycle** aligns on the entire C after j emissions. If there is no supported
  winner, keep Joint.
- **Before** also requires the Mass immediately before this C, if present.
  **Inside** instead uses the preceding Mass from another turn around the same
  cycle, the last token of C. Both fall back to Cycle.
- **Shift** starts as Cycle. When Cycle would continue repeating, advance one
  more position and try the same width again, now a rotation of C. Keep Joint
  without support. **After** does the same and also requires the first Mass of
  the preceding turn, retaining C as well as the next token in full. Use Shift
  without support. This comparison holds the moment of decision fixed while
  adding one position.

After a changed emission, resume ordinary Joint and allow **no further
intervention**. Check recurrence afresh beginning at the state immediately after
that emission. Keep the original limit of 64 total tokens. Distinguish a path
that returns to the same cycle after changing words from one reaching a
different cycle, an explicit End or the limit.

## Comparisons

On the sample, report the four original writers, incidence and concentration of
provable cycles, then how often each intervention actually reaches End. Measure
effects on exact first, second, third and sixth prefixes including early matched
End. Separately keep full six-token references in the middle 80% of each book by
paragraph index. Forcing End or refusing to continue trivially removes cycles.
Check the amount of direct evidence for that End and compare early exact matches
at the same prompts.

On Visible requests the prompt reaches the proposed change without any previous
writing error. Report direct first and two-token gains and losses against Joint,
volume-level variation and support for the extra origin before C. Check which
rule still has corroborating observations at the additional position. Separate C
containing at least one known alphabetic word from C consisting entirely of
other tokens. Both the Sample and Visible results need this distinction.
Development showed that most generated cycles contained words, whereas most
visible cycles involved marks. Development also showed many superseded choices
returning to the original cycle. A higher rate of endings by itself does not
establish better construction.
