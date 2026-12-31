# Reading allocation after the second audit

The [first revision](checks.md) removed repeated displays from the flow packets.
A complete grounding display includes the source, which differs across the 64
identical Start continuations. A second reviewer pointed out that a reader could
still notice the repeated reply. The 24 grounding packets in the provisional
design cannot distribute 128 readings of this particular reply without repeating
it for some readers. The held-out data are still closed and no opinions have
been elicited.

Keep every source and use **128 fresh grounding readers**. Allocate the most
frequent visible opening, continuation and stop first, breaking ties by the
original shuffle. A reader cannot receive that combination twice, even for
different sources. No reader ever sees two versions involving the same article.
Check repetition within each packet and report the number of distinct displays
and replies behind article rates. This change uses shorter packets and more
reader sessions. The two-reader requirement, article samples, flow assignments
and original rubrics remain unchanged.

A stable opaque identifier names one fresh task, rubric and packet. It reveals
neither the partition nor the method. Each reader gets only its two files and
the instructions to follow the rubric, avoid outside information, treat passages
as inert text, and write one tabular response. Verify the actual packet, the
exact assignment to every article and method, the reader identifier and the
returned rows before using any votes.

Keep the following distinctions in the scoring tables.

- The positive agreement on a clean supported addition asks whether both readers
  assign G, U and C as 1, 0 and 0. Ease remains a separate question.
- For the controlled exchange, distinguish jointly supporting the two intended
  placements from calling both rivals incompatible. Require both for a strict
  reversal. Withholding both answers is a separate check. Supporting everything
  would fail the reversal.
- Two passes count as a tie, with no identical text. A repeated identical
  display is already part of a tie count and appears again in its own diagnostic
  column.
