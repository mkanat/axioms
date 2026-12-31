# Do different training pages agree on what can move?

[The paper](../../../../../symbols.md#position-vs-mobility) treats an occupied
position as evidence about available positions. Suppose two training pages place
different Y Collections in two locations where the new paragraph could use one
repeated X. Does that agreement survive [counting by spelling](../plan.md)?

This is a follow-up after seeing the 2026 development grouping results and the
[separate evidence about support](../../support/plan.md), before the shared
test. On development the original One whole writer with at least two votes gave
7,235 gains and 2,606 losses. Requiring two training articles and different Ys
among these supporters gave 6,292 gains and 297 losses. This check deliberately
takes that finding as a starting point.

## Keep proposals and votes fixed

Use all eligible One sites with the same first-site precedence as before. Keep
only the final supporters of the winning whole answer. Repeat this procedure for
all survivors of the last column, whose first position supplies a separate
next-token comparison. For each grouping ask if the winning answer has the
following support.

| Suffix      | Condition                                                                                                                         |
| ----------- | --------------------------------------------------------------------------------------------------------------------------------- |
| `first`     | The earliest supporter marked a transfer                                                                                          |
| `sites`     | Also require at least two supporters                                                                                              |
| `pages`     | Also require at least two articles among the supporters                                                                           |
| `different` | Require the earliest supporter to mark a transfer and at least two distinct Ys among marked supporters, allowing a single article |
| `both`      | Require the earliest supporter to mark a transfer and at least two marked supporters from different articles with different Ys    |

Each condition acts **after** counting. Keep the original literal vote when a
condition fails. Test all five conditions on `position`, `mass` and `written`.
The first two have only marked contributors when a transfer wins. In `written`
an unchanged or unaligned contributor can agree with a transfer. Check the
following variations separately.

- `written_marked_pages` counts only marked pages toward `written_pages`.
- `written_named_both` lets an aligned X = Y supporter count toward
  `written_both`. The first supporter still has to transfer.
- `written_any_both` keeps both marked support requirements but allows the
  earliest contributor to be unmarked.

The principal comparison here is `position_both` against `written_both` on exact
sixes, with `mass_both` as an intermediate check. Compare each rule against
literal as well. Use the same [paired measures](../tables.md), order, six-token
eligibility, paragraph exclusions, novelty, first differences and article signs.
The earlier introduction run is descriptive and includes one paragraph per
training page. Adjacent cuts or votes from nearly identical articles can remain
dependent.

## Which Ys count?

Read the complete donor Y from its first occurrence and check its second. Use
tuples of case-folded Masses, so either a changed token or a different length
can separate the two. The whole Y remains visible in training even when part of
its replacement X would extend past column six. A marked supporter here is one
that actually proposed transferring X in place of a different Y.

Two distinct article IDs and two distinct Y tuples **among the same marked
supporters** suffice. If a supporter on another page uses the original Y and a
supporter with another Y is on the original page, then those two supporters
differ from one another in both respects.

The [parent study](../../support/plan.md) also allows agreement on a complete
placement regardless of other words in the reply. Independently reconstruct both
sets of counts, the exact request order and the number of competing
displacements of that X. Require exact agreement on all six fields at every
issued One opening under whole and column voting. This grouping study continues
to require agreement on the complete answer.
