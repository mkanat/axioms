# When does the matrix actually force a completion?

Suppose we kept **only** the
[displacement sets](../../../../symbols.md#4-combining-the-matrices). The
training rows are lost. Could we still know the answer that every possible
[One](../argument.md) writer would have to give?

## A forced English completion

Consider the matrix obtained from the single row **very very good**. Ask for the
next position after **very very**.

- The matrix requires **good** two positions after **very** somewhere.
- Only those two spellings were observed. The middle position cannot be
  **good**, as two consecutive copies of **good** never occurred.
- So every underlying collection must contain **very very good**. Every one
  matches both visible positions. The next real word cannot be **very**, since
  two copies of **very** two positions apart would be required.

Is the answer forced? This depends on how the observation was recorded.

With only real positions in the matrix, we can add the row **very very**. That
changes no displacement set. One can now also stop here. Repeating this extra
row enough times can make an actual vote prefer End.

Now include [End](../../../../symbols.md#direction) when recording positions.
Only **good** appears one step before End. This rules out both stopping at
**very very** and adding rows which would permit that stop. No real word can
follow **good** either. Now **every** One choice, under **every** collection
with this matrix, must write **good** and then stop.

Forcing a first word need not force the whole reply. With rows **go now** and
**go now now**, even recording Start and End forces only the next real choice
after **go**. The two rows themselves allow different times to stop.

## Exactly which alternatives are left?

We can solve this without guessing a training collection. It is a question about
whether placements are available. A vote could further narrow them.

Construct the individual candidate rows. Use each observed real Mass as a
possible occupant. Include the selected boundary symbols in their fixed
positions. Keep every nonempty real row whose every signed displacement,
including zero, belongs to the matrix. The search is finite. Even the distance
between its first and last positions must have been observed. A large vocabulary
can make this enumeration expensive.

For each observed cell entry, assemble the group of candidate rows witnessing
it. A training collection can have that matrix **exactly when** it takes rows
from this list and includes at least one member from every group. All its pair
observations are permitted, and it omits none. There is no conflict between
groups since a displacement relates positions within a single row.

For an opening `q` try each positive width `w`. The following two adjustments
enforce that the longest visible ending has **exactly** that width.

1. Remove from every group any row containing `q[-w-1:]` if `w < length(q)`.
   Such a row alone would force a longer alignment.
2. Require an additional group of the remaining rows containing `q[-w:]`.

An empty group rules out that width. Otherwise taking all remaining rows works.
For a given reply `r`, mark every remaining row that has `q[-w:]` followed
directly by `r`. Always allow testing End at the real end of a row, regardless
of whether the matrix recorded it. By [projection](../argument.md), this checks
an entire continuation even if a writer reopens after each word.

- **Possible** means that at least one remaining row is marked.
- **Required to be available** means that some required group has **all** its
  remaining rows marked. Otherwise one can take all the unmarked rows and still
  meet every requirement.

Across all feasible widths, take the union of the possible answers and the
intersection of the required ones. A unique possible next answer, counting End,
forces the choice. Two answers that are always both available still leave a
decision. A nonempty union with an empty intersection means even availability of
any one particular answer is uncertain.

## The real-only case has a shortcut

To decide feasibility at width `w` without boundary symbols, it suffices to
consider **one minimal interval per observed displacement**. A witness of
distance `d` needs `d+1` positions, the specified endpoints and compatible
internal placements. Cutting a suitable witness down to this interval preserves
all its internal observations and cannot introduce a forbidden longer ending.
For each displacement one may choose a different interval. Their union as
separate rows realizes the same matrix.

For each compatible interval take the **longest** suffix of `q` occurring
anywhere inside it, with length zero for no match. Minimize this length over the
possible intervals for a given displacement. Call the **largest** of these
minima `L`. It is the smallest attainable opening width. Each collection needs
one witness for each displacement. Choosing a least-matching witness for each
gives the converse. If the last visible Mass never occurs, no positive width is
available. Otherwise every width from `L` through the longest compatible ending
`G(q)` is attainable. One can add just that visible ending.

For a real reply `r` of length `h`, let `H` be the greatest agreement at the end
of `q` and `q` extended by a nonempty prefix of `r`. Apply the
[enlargement argument](closure.md#exactly-what-could-be-changed) starting from a
collection attaining `L`. The permitted opening widths for that reply are
exactly

```text
max(L, H) ≤ w ≤ G(qr) - h.
```

A fixed matrix can therefore leave the original alignment width uncertain.
Adding just the matched opening as its own row can always permit End when the
matrix ignores boundaries. So a **real** next Mass is never forced against
stopping in that case.

## Complete finite check

The [solver](worlds.py) was checked against direct enumeration of all 16,383
nonempty subsets of the 14 binary rows of lengths one through three. For each
subset and each of the 14 openings, compare all attainable widths and all
continuation prefixes through End. The direct calculation scans each possible
training collection and groups those with exactly equal matrices. The solver
receives only the matrix and individual candidate rows, and treats opposite
signs of the same observed pair as one obligation. For real-only observations
the least matching interval calculation and the full interval formula must agree
as well.

For each kind of observation the same 229,362 collection and opening pairs gave
98 silent openings. Here are the [counts](worlds.tsv) on the remaining 229,264.
End is always a possible **kind of decision**, even when its position is omitted
from the matrix.

| Consequence of the recorded observations                     | Real only | Include End | Include Start and End |
| ------------------------------------------------------------ | --------: | ----------: | --------------------: |
| Distinct matrices across all collections                     |       101 |         161 |                   621 |
| Several possible opening widths                              |    90,240 |      89,664 |                89,056 |
| Exactly the same set of next choices in all realizations     |    57,744 |      66,872 |                67,992 |
| No next choice common to all realizations                    |   149,664 |     147,488 |               146,730 |
| Immediate End forced                                         |    19,184 |      19,784 |                20,124 |
| Same sole real choice in all realizations, regardless of End |    12,896 |      13,792 |                14,476 |
| A real choice forced even against End                        |         0 |       2,080 |                 2,248 |
| Same nonempty continuation through End forced                |         0 |       1,840 |                 2,008 |

The last three rows overlap. For example a forced nonempty continuation also
forces its first real Mass. The table weights each underlying collection once.
The `matrix` rows in the linked file instead give each distinct matrix one count
per opening. Many collections share the same evidence. These finite counts
illustrate what the representation loses and retains. They do not estimate the
prevalence of forced answers in English.

This supplemental calculation uses no prose data and changes none of the
predeclared writing trials.
