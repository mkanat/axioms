# Check the linked counterpart across the whole split

This extension follows the [original sample protocol](plan.md). We had seen
calibration and development audit results, including omissions in four sampled
calibration queries, and the shape of the development score file. This second
check uses the **known pairing only after the predictions have been sealed**.

For each split and projection, reconstruct all corresponding pairs from their
original source addresses, and count the paragraph incidence of every shared
single spelling and consecutive pair in either edition. The same spelling can
occur many times in one paragraph. Count that paragraph once. Check the order of
the private answer mapping, the score for each corresponding pair under all 14
choices (including a zero wherever the pair is unavailable or the method gives
it no positive evidence), and the report on complete cohorts.

The whole-split comparison takes the published top scores, choices and tie
counts as supplied. The [smaller check](verify.py) independently rebuilds them.
Compare all per-cohort counts for each direction and method, including unique
reciprocal choices and strict approvals. Use counts of each tie size to
recompute the credit obtained by sharing one correct answer equally among the
tied alternatives. Check the report's rounded credit to one millionth of a
summed credit.

Count how many pairs have a common spelling, how many have at least one route
using the declared ceiling, and how many could qualify if the ceiling counted
training rows only. Also count what would happen under two related changes.

- Include the training rows plus the one pair under examination. This counts one
  more occurrence in each edition for a new pair. It asks how much the **other
  incoming rows** matter.
- Exclude just the pair under examination from the full counts. This asks how
  often counting the pair **itself** closes its last route. Zero other matches
  are allowed because these two texts already supply positive evidence.

The compared pair remains present in the search under each diagnostic. For
training, the first alternative counts each training row exactly once. None of
these alternatives issues predictions. Excluding only a linked pair requires
knowing which two rows correspond, so any changes measure sensitivity of the
admission rule. Counts for these variations can overlap.
