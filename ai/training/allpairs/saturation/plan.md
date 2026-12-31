# Large sample protocol

Keep [the earlier rule](../closure/README.md), reopening all Mass pairs at all
uses, requiring distinct source rows within a shift and allowing reuse between
steps. Use all of prepared casefolded Brown train, punctuation included. No test
data or semantic decisions. Count unordered pairs of different Masses. Seek the
exact terminal answer or certify lower and upper counts. Bound from above by
every pair having any choice of two positions in distinct rows with a common
nonzero signed shift. Build a lower bound by propagating known pairs through
actual shifts. Track when each bound holds and check against exhaustive small
examples. This is an algorithmic study of saturation, without estimating
predictive performance.

## Requested replication after the baseline run

Use the identical procedure on Books train, and separately on Brown train with a
shared start token and a shared end token added to each row. Check the upper
bound from pairs that cannot occur in distinct rows. No validation data enter
these runs either.
