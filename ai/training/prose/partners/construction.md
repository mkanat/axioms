# Can a new continuation be assembled after the first position?

A [partner](plan.md) can supply a familiar continuation in an unfamiliar
location. Even a completely new `x f` leaves the six positions starting at `f`
observed somewhere. The
[exchange](plan.md#two-follow-ups-specified-on-the-pilot) experiment changes the
first word of a borrowed tail. This follow-up holds the first choice fixed and
lets the writer change later positions.

We set out these comparisons after examining the main development results and
before measuring this construction. The starting point is
[the paper's example](../../../symbols.md#alignment-by-mass) where a Mass stays
at +2 across different intervening Masses. If one intervening word differs, what
can the remaining positions tell us?

## Two starting populations

Start with the main openings `P x` whose final pair has never occurred. Use two
populations, reporting them separately.

- `across` takes every opening with at least one two-sided partner donor. The
  original continuation comes from that set, by column.
- `agreement` takes every changed reply of the [selected writer](agreement.md).
  Use the same set of voters as the stage that authorized the change.

Keep the donor order, spelling `y` at the origin, and original first choice `f`.
Every method can stop by writing End. Comparisons are through six positions.
Every occurrence of `x` in training is available for the added checks of later
positions, including articles used earlier for a partner or a donor. No
positions cross paragraph boundaries. Ties among donor choices use the earliest
donor, and ties among `x` choices use the earliest `x`.

## Allow a donor to return

In the original vote a donor survives at distance +d only if it matches every
choice already made. Compare allowing **any** donor in that original set to
participate when it has the same Mass at +(d−1) as the one just written. Include
a separate comparison requiring the last two written positions, starting with
just one where necessary. Each can resume using a row set aside by an earlier
choice.

- `one` and `two` use the last one or two positions. Count appearances at +d
  among the participating donors.
- `joint` starts from the same donors as `one`. Count agreements with
  occurrences of `x` that have the last generated Mass at +(d−1) and the
  proposed next Mass at +d. Each pair of a donor and such a training occurrence
  counts once. In the absence of an agreement keep the ordinary donor vote at
  that step.
- `shift` moves both distances used around `x` forward by one. `column` keeps
  distance +d but drops the condition at +(d−1). `strict` keeps the joint
  comparison while requiring all previous choices on the donor side.

This asks whether the **same directed position**, the **word just written** and
the **complete history of donor choices** each matter.

## Continue from a different observation

Keep the first three choices `f g h`. Seek observations `x z g h` with `z`
different from `f`. Use only these observations to continue, voting by column
while requiring each successive choice. Keep the original reply when a required
position would be End or no such observation exists.

Compare this `bridge` to three changes. `late` uses `x z … g h` with one extra
position, `last` uses `x z … h` with the same distance to `h` and no condition
on the intervening word, and `early` keeps just `f g` and continues from
`x z g`. All three still require `z` different from `f`. A new six can be made
even when the first position has never followed `x`.

## Measure exact construction

Check the same starting openings for all methods, and separately the proposals
whose first word has never followed `x`. Also report clear paragraphs. Count
exact two, three and six ordinary positions, full answers through an earlier
End, gains and losses against the starting continuation, and whether the benefit
survives when comparing equal sets of active openings. Search every proposed six
in training using the independent [overlap scanner](../overlap/scan.cpp). Record
separately the number of new sixes and how many actually match the author. An
unfamiliar six is easy to assemble. The much stronger result would be to recover
the author's unfamiliar combination.

An active opening for `one` or `two` has at least one previous donor that
rejoins. For `joint`, `shift`, `column` and `strict`, at least one vote has
support from an observation of `x`. Each bridge is active when at least one
qualifying `x` row is available. In paired counts, `active` requires both
methods to be active, except that comparisons to the original require only the
trial. An active choice may still leave the answer unchanged.
