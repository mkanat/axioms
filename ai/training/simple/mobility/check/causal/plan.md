# A deletion experiment on entirely new placements

This is a follow-up to the [independent replay](../README.md). We saw the names
of the 60 training claims with no placement before the third round and two
suspected paths worth examining. One ends in `endemic` ↔ `found only`, the other
in `UK Singles Chart` ↔ `Australia`. We will examine **every** such claim. This
check uses only the same training introductions and their original row numbers.
It involves no later evaluation articles.

1. Rebuild all observations using
   [the frozen Python procedure](../before.sha256), including every observation
   for pairs that never reached publication. For each third-round placement,
   enumerate all eligible adjacent teaching pairs which could have supplied its
   changed origin. A literal neighbor is still required on the opposite side.
2. For each eligible teacher, follow all supporting placements in its two
   permitted row classes. A placement here can use literal matches alone, or a
   teacher from the remaining single permitted class. Follow every such route to
   its original literal placements. A teaching pair needs two articles and two
   different sets of immediate neighbors in each edition. One article can
   support several paths.
3. Remove a single earlier **correspondence** from the available teaching pairs,
   and recompute every dependent placement and publication decision. Separately
   remove a single **paired page**, preserving the original classes. Distinguish
   losing some placements, losing publication, and losing all placements. Report
   removals among the final observations separately from removals of other
   source pages.
4. Check whether several earlier pairs must be removed together to suppress
   publication. Identify alternatives that survive a single deletion. Rebuild
   selected cases directly from the original texts with the interventions
   applied, checking the downstream positions.
5. Use [publication metadata](../../../../corpus/simple/plan.md) for attribution
   only. Give a trace of each of the two suggested examples and look for another
   instructive case where one earlier correspondence is essential. These
   examples are selected demonstrations.

Every step of the original process is monotone in the supporting observations.
Removing a qualifying correspondence or a paired page can only remove usable
origins. No placement rejected earlier can become available as a consequence of
these interventions. This is why tracing all surviving alternatives within the
original evidence suffices. Deleting an individual word **inside** a page would
require a different check, since that change could create a new interval.
