# Which edge should we write from?

[Similarity from Symbols](../../../../symbols.md#direction) points out that
reversing a sentence preserves unsigned distances. Start and End can distinguish
the directions. This trial asks a different empirical question. Given the same
oriented evidence, does the choice of which position to fill **first** affect
the finished description?

We planned this after the first development scores and a rehearsal of the
[breadth trial](../breadth/plan.md). It is a separate experiment, outside the
choice of `selected`. Keep the same blank requests as before. Use both
`unaltered` and `broad` all the way through. These are the same pages with and
without transferring Collections supported by their immediate flanks. Do the
transfers before deciding where to start generating. The writers receive no part
of the target short row, no target length and no indication of the last correct
word.

## Write one position at a time

Suppose we have already written a positions from the left, b from the right.
Every surviving row agrees with all positions written so far and has length at
least a+b. Let each row supply its next Mass relative to the chosen edge. A row
of length a+b votes to finish. Otherwise, counting from zero, ask for column a
or length−1−b. Elect the most frequent supply, breaking ties in the usual order.
Keep every row supplying it. If we elected closure we are done. Otherwise take
the new position as settled and repeat.

Use four different orders

- `left` from Start toward End,
- `right` from End toward Start,
- `left_right` alternating between the two, beginning on the left,
- `right_left` alternating in the opposite order.

Write all finished descriptions in reading order for assessment. These rules
always leave at least one complete witness. Until closure the number of
positions yet to fill shrinks within each survivor. So they finish by the
maximum admissible length without a cap. Every written description in this group
belongs to its pool. Its wording can still be new through earlier transfers.

The first comparison is `right` versus `left` on the same transferred evidence,
by exact full descriptions through End. Count the two directions of change,
first and last Mass separately, length and complete recovery. Use the same
comparison on unaltered rows. Report alternating orders alongside them.

## Can the inferred End itself move?

Also try both changes below in all four orders. Each estimates length by the
most common distance to End in the currently eligible rows, breaking ties by the
first contributor.

- `fixed` admits only that length at the outset and keeps it.
- `replan` re-estimates length every time a position is about to be written.
  Only supporters of that length propose the next Mass. After the decision, keep
  **all** previous survivors that agree with it, including other lengths. Count
  revisions to the estimated length as well as changes to the answer.

If a left-to-right writer repeatedly uses the
[independent columns](../breadth/plan.md) with its own previous output as a
prefix and takes one more Mass, its first column after the prefix is exactly
`replan_left`. It must finish on one existing candidate because every iteration
leaves a witness. In contrast, writing the other columns simultaneously, as
`parallel` does, can assemble an answer absent from the candidate set.

## Can positions from different pages combine?

Keep the same `parallel` comparison and test reopening from each edge, with and
without the initial fixed length. At each position use all supporters that agree
at just the most recently written adjacent column from the same edge. An
observation from a different row can now re-enter. Stop after 48 Masses if the
next decision would continue. A stopped row that failed to reach its boundary
counts as a miss. For every reopening, count how often it writes an answer
absent from the current pool and how often that answer is exactly right.

Mirror small invented candidate sets and check that switching edges reverses the
orders and returns the same decisions. Check the reference implementations
against already sealed whole, forward, independent and reopening answers. Tie
behavior follows page order even in reverse.
