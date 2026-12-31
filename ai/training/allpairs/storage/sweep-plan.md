# Additional query after Brown storage benchmark

An extra experiment motivated by the high cost of expanding every relationship.
It has no score. Use the same Brown pool and 10M training prefix as in
[the original plan](plan.md). Use every pair of distinct positions i < j with
the same Mass as an interval origin. Count all strict interior witnesses once
per such pair. Measure per-interior-position and per-endpoint-Mass totals with a
linear sweep. Compare both arrays against explicit expansion on Brown and on
synthetic rows. Report number of covered occurrences, triples and runtime, and
note what this aggregation omits. No modeling choices or held-out evaluation.
