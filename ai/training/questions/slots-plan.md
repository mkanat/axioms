# Which position should remain?

The [omission check](omission-plan.md) on spelling and addition heads found that
both readers rejected keeping `ever` in statements in all 29 changed
single-removal cases. Can the training text tell us when to drop it, and where
to leave other restored Masses? Use a different setting. Let H be any plain
mover, so H itself must return to the statement.

After learning the 90 permissible insertions Z, we inspected training counts and
available group sizes. There are no training statements of form `A ever T .` for
any learned opening A. For plain movers we found none of form `A have ever T .`,
but 50 of form `A don't ever T .` and 103 of form `A won't ever T .`. There is
also sharp asymmetry elsewhere. In statements, `guys` appears before `are` in
this position, but `already` appears more often after `are`. No new reading
judgments were available.

## Decisions and evaluation

Keep every as yet unused development or test Tatoeba group winner of form
`H A Z B ?`, with plain H, a witnessed A and a nonempty B. Use the first
qualifying A as in the insertion study. These 1,045 questions include 400 with
`ever`, of which 345 begin with `have`.

1. Compare `A H Z B .`, `A Z H B .` and `A H B .`. Apply the previous family
   spelling choice to each of the three, preserving every other word. Use the
   first order as the default.
2. In training, count occurrences of H next to Z on each side immediately after
   any A, with at least one following word. Prefer the side with more witnesses.
   When neither appears, pool the counts over H and choose the better supported
   side there. Break ties by the default.
3. **Omit Z** only if neither order occurs with this H and there are also no
   statements `A Z T .` with nonempty T in training. Compare always choosing one
   of the three, using the individual or pooled positions only, keeping Z with
   the second rule, and using either absence by itself to omit.
4. Have two new readers judge each candidate for grammar and proposition with
   the [same reading procedure](reading.txt). Score whole forms, agreement,
   cases with no acceptable alternative and cases with several. Compare `ever`
   to other candidates separately. Check concentration by contributors and near
   repetition in training.

This tests whether an observed position can veto a proposed omission. The
alternatives need not all fail when none of these positions was seen. A
speculative rule suggested by one word can fail on others. The questions are
fresh while the source and the readers' model remain familiar.

## Clarification

"With `ever`" here means that Z at the chosen site is `ever`. Six additional
questions contain the same word elsewhere. The program picks an earlier site on
those six and they remain in the other group.
