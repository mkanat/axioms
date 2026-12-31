# When can asking again change a decision?

The [paper](../../../../symbols.md#3-changing-the-origin) asks what survives a
change of origin. Re-reading a newly written position can remove candidate rows
or bring other positions into consideration. There is a useful limiting case
when this can never improve a proposed answer.

## A stable choice

Fix a paragraph, a finite collection of candidate short rows, and the votes each
receives. Include the existence and location of End in every row. Suppose a
supplied beginning does only the following.

1. Retain the candidates that begin with the supplied words.
2. Use the same ordering by whole-row support, with the same resolution of ties.
3. Report what remains of the winner, including its End.

If row C wins and we supply more words from C itself, C remains. All copies of C
retain their votes. Every other surviving candidate retains the same support and
none can newly outrank C. This holds at each later cut, including when there are
no more words in C. Repeating the operation copies C through End. The argument
includes choosing the best available fixed level of evidence first. A winning
candidate at that level still qualifies at the next cut.

A separate sufficient condition applies to a writer already taking one position
at a time. If all inputs to a decision can be recovered from the paragraph and
the visible beginning, the same next word follows upon recomputation. Induct on
the number of remaining words. These statements do not assume the preferred
answer is true.

## Two ways the conditions can fail

Consider five invented two-word rows, in order.

| First | Second |
| ----- | ------ |
| A     | p      |
| A     | q      |
| A     | r      |
| B     | s      |
| B     | s      |

Taking the most common word in each column gives A s. Requiring the first column
to be A and voting again gives p, q and r one vote each. The earliest witness
gives A p. The initial whole was absent from **every** contender.

This provides a positive control. Try the
[parallel, serial and reopened column decisions](../../write/breadth/plan.md).
The parallel writer can also change its estimate of End when restricting to rows
with its own first word. As the [direction study](../../write/direction/plan.md)
points out, there is always at least one surviving supporter for a next word
written by this parallel rule on a nonempty initial group. A finite group of
finite rows cannot continue forever, so one-word recalculation returns an actual
supporting row. Compare the predicted first disagreement on whole answers to the
independent writer that recalculates its plan from left to right. Check full
generated responses on a sample.

A different possibility arises when the supplied beginning excludes every whole
candidate. The writer might refocus on a shared **ending** of that beginning.
The next word could supply an origin where no position was available before.
Inspect the published writer evidence at successive cuts. Group the supplied
prefix by availability of support from Start, support at an aligned ending only
or neither. After one matching word, count each transition and check the effects
of changing the remaining proposal.

## Development and confirmation

The stable-choice observations and the first-order development comparison
precede these more specific checks. The observed primary decisions were stable
at Start. Reopening after a supplied prefix sometimes changed the answer. The
separate description writer had already evaluated parallel and replanned whole
answers. Freeze the comparisons before the final pages.

Cross the choice at Start (the development winner or its matched control) with
the later choice under the same or the prefix-winning rule, with or without
transferred words. Also check parallel, serial and reopening under both
controls. Score direct and recalculated answers on the
[same questions](plan.md), including the new remaining sequences of at least two
words.

For diagnosis only, compute an upper bound allowing the successful time of each
new request to be chosen **after** seeing the hidden answer. For each cut assign
zero further requests if the answer is exact. Otherwise consider the later
positions reachable by accepting one or more correct initial words before the
first disagreement. If any later position can finish, take one plus the least
number of additional requests from those positions. If none can finish, record
that the answer is unreachable. Walking backward from the terminal cut is
sufficient. This quantifies how much an ideal choice of re-reading positions
could recover and whether more than one change is necessary. It is never used to
choose an answer.

As an independent check, take 256 pages by a hash of the ordinal, before reading
any reference labels for that run. Generate all the way through End, including
after a wrong word, for intervals of one and three. Use a cap of 48 real words
with one last decision about End if needed. Require exact agreement at each
visited publisher prefix, and the same first disagreement as the full-roster
calculation on paired references shorter than the live cap. The small pilot uses
32 pages. Preserve each trace and its digest separately.
