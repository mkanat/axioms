# Is a second placement also persuasive in other orders?

The [reflection check](design.md) showed that both orders often chose weak
candidates when the numbers of matching positions K and uninterrupted ending F
were equal. On development the subset with a genuine reversal, both orders
passing and matching (K,F) yielded 647 correct normal choices and 576 reflected
ones. The original One column got **961** correct on those 5,673 cuts. This
motivates a supplementary choice and a stronger positional test. We wrote this
plan after those results and before counting either follow-up or inspecting test
outcomes. Both follow-ups use the
[paper's alignment by Mass](../../../../symbols.md#alignment-by-mass).

## Keeping the literal choice when strength survives reflection

The revised rule begins with the writer's original main choice. Keep One if the
reflection changes the visible words, **both** versions pass and the reflected
(K,F) is at least as high as the original. Compare K first and F only if K is
equal. Otherwise keep the original rule. Nothing about the words after the
opening enters this choice. Materialize its changes to One in the
[shared format](../../files.md), retaining the writer's original six-position
reply at any remaining change.

Measure exact first-position gains and losses over the original rule and over
One, both across all changes and at the first change per page. Count opposing
articles. Compare the stricter condition requiring a **higher** rank, deferring
whenever both pass, deferring on a tie within the ordinary choice, and adding
the rank comparison after that tie check. All these policies agree with One when
the original choice does. For a control on the original ballot's own strength,
compare the gain to the **mean** gain from withholding the same number of
changes per group without consulting the reflection. Group actual changes by W,
d, K, F, votes for the winner, total support, tie flag and number of
alternatives. Compute the mean over every possible subset of that size from its
group's wins, losses and misses. Report cases where the subset is nonempty and
the remaining pool is also nonempty separately. This last comparison uses group
sizes from the full evaluation for diagnosis only.

## Trying every order

Use the audit's original sample from **actual primary changes**, one opening
from each of 4,096 equal-sized ordinal strata or all changes if fewer are
available. These were selected **because the writer chose a new reply with the
original order**. They cannot tell us how often rearranging any arbitrary
opening would help. Among the last eight visible positions, keep X and the
nearest Mass fixed. Try every distinct ordering of the others, up to 720 in all.
Include unseen and repeated Masses. Check ordinary and reflected ballots against
the original record, then exclude the original order from comparisons.

Keep X, d, W and the original literal fallback fixed. For each order count the
answers using only the alignments stored by the audit. How often does an
alternative also pass, retain the ordinary word or agree with the author? How
often does its evidence equal or exceed the ordinary (K,F)? Compare deferring
back to One using one such order drawn uniformly, with deferral using the
precise reflection. Keep the first eligible sample per article as a second view.
Average within each opening before combining openings so that a cut with 719
alternatives has the same weight as a cut with one.

There is a stricter check. Among the other orderings, retain only those
preserving the final W+1 Masses and for which the nearest least frequent
eligible origin is still X at distance d. Preserving W+1 retains both the
attested ending and the reason it cannot extend. It preserves One's ballot
exactly. Those counterfactual prefixes would obtain the same literal evidence
and the same earlier origin even if we recomputed both. An order effect can then
come from the positions of other Masses farther back. The author's choice
remains the reference for the _original_ opening. We have no ground-truth
continuation of a reordered prompt.
