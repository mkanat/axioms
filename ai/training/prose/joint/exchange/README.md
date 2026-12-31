# Returning an earlier Mass in a new position

Suppose two openings align everywhere except at one position. Call its Mass X in
the present opening and Y in a training article. The training article used Y
again shortly afterwards. Will X return in the same place? The
[paper's alignment by Mobility](../../../../symbols.md#alignment-by-mobility)
makes this a way to use evidence about one position to infer another. The
[small English example](../demo.md) shows each step on three invented documents.

Take the [one-difference observations](../gap/) with the last visible Mass held
fixed. If the differing position lies d places before the first proposed word,
replace each later Y by the **address d**. Two marked answers can agree even
when their Ys differ. Two occurrences of the same spelling at different
addresses remain different. A vote for an address reads the Mass at that
position in the current prefix.

The [primary question](plan.md) requires the same address and set of return
positions with different Ys on different training articles. At one, there must
be a return at the very first position. At six, it can occur anywhere. The
remaining words of the witnesses are allowed to differ. Count witnesses before
seeing the author's answer. Require six real author positions to score at six.

## What the checks isolate

- With `winning_site`, keep every unmarked word and compare the new X with the
  contributing article's own Y. This removes the advantage of choosing a
  different contributor.
- With `after_vote`, choose the earlier unmarked reply and then make all the
  corresponding substitutions. This checks the benefit of marking before
  combining different spellings.
- At exactly the same positions, try an earlier neighbor of X or a visible Mass
  nearest in total training occurrences. Equal counts are tabulated separately.
- For each proposed return at column j, numbered from zero, look for X recorded
  again d+j positions after X in **any** training paragraph. If any of the
  required distances is absent the proposal has a `new_distance`. Check familiar
  Xs separately. A complete proposed six can be new even where every individual
  distance was seen.

In the tables `evidence` and `transfer` use the original unmarked gap vote for
comparison. At one this can differ from Firm. The `fallback` rows keep the named
baseline on every other opening. Here `gap` uses Firm for one and Main for six,
`strong` uses the selected literal control, and `returns` uses the
[independent return study](../../returns/support/plan.md). In `coverage` the
comparison for `only_here` and `same_return` is Strong. For `different_return`
it is the other return writer. The `returns_only` row compares that writer
against One.

The [running instructions](../reproduce.md) separate writing, proving which
positions appeared, scoring, and [independent checks](check/). Each accepted
position also supplies a new question. Does [repeating the decision](../recur/)
restore it, can [a pair of returns](../repeat/) help write the next word, and
can [a different endpoint](../slot/) be substituted too?
