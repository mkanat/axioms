# Does the smaller Collection matter beyond the nearest aligned positions?

After the [stability comparison](stability.md) on development, the raw vote from
the smaller Collection yielded 790 hits and the existing nearest vote 792.
Requiring that the primary choice agree with the smaller vote gave 852. We
specified this next control before comparing decisions that require agreement
with the other raw methods and before seeing test outcomes.

## Which agreement?

Use the same 4,096 sampled changes. Keep the primary choice only when it equals
the word offered by a second vote. Try each of the
[ten existing ballots](../plan.md) in turn, using the previously recorded
choices. A silent vote cannot agree. Fall back to One as before. Include two
simpler checks.

- Did the occurrence supporting the primary choice itself match the whole ending
  of W positions?
- Did **any** occurrence of X at distance d match that whole ending?

As in the earlier comparison, count exact next Masses and paired changes against
requiring agreement with the smaller vote. Repeat on first sampled changes per
article. A sample selected for changing One in the primary order cannot compare
the overall coverage of these writers.

## When can the two checks differ?

The nearest vote uses all placements with maximal F, where F is the number of
consecutive agreements immediately before the target. The smaller vote uses the
last W and X at d and prefers the most agreements, then the longest F. **If X
and the entire W ending were ever seen in alignment, the two votes must
coincide.** In that case W positions agree and F reaches W. Votes with even one
disagreement cannot reach that count or that F. The winning positions and the
tie condition are then identical. The smaller vote can differ from the nearest
vote only where no such alignment exists.

Partition the sample before reading outcomes into openings where

1. the primary choice itself matches the whole W ending,
2. some placement of X matches that entire ending but the winning position does
   not,
3. no such placement exists.

Check the required equality in the first two groups. Compute ordinary and
first-per-article comparisons separately for all three groups. The last group
isolates the paper's question about the value of
[positions beyond a continuous match](../../../../symbols.md#4-combining-the-matrices).
Since every observation retains X, the group can still contain examples where an
offered word followed the whole ending somewhere else.
