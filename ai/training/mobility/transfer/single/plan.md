# Can a large observed inclusion license a new use?

## First pass, frozen before reading the constructions

Train on Brown train only. Use the complete supplied rows, case folded. Keep
punctuation and other nonwords as origins. Each possible center and replacement
is a distinct alphabetic training Mass. Compute exact sets of (origin, signed
displacement) for every word at all nonzero distances in its row, then the
restriction to one token on either side. Also form the set of ordered immediate
neighbor pairs witnessed around an interior occurrence of each word.

For each of the three representations compare **every** training word A with
every other word B. Choose the highest positive directional inclusion |A ∩ B| /
|A|, breaking ties by the smallest SHA-256 digest of the replacement. No
sentence, tags, spelling preference or future origins enter this choice. The
denominator is constant for A, so this is exactly the maximum number of common
entries. Also prepare intersection over union and a directional version with B's
occurrence count between half and twice A's. Freeze all maps before constructing
any held examples. The information used to break ties is a reproducible
arbitrary ordering.

After a count-only inventory we know the main winner is often a very frequent
word and that 95% overlap at high support is scarce. Falsify the following
claims first, before any choice of a better rule. Use the Brown development
documents. Take alphabetic interior source words in rows with 6 to 45 supplied
tokens. Remove exact training rows. A new frame means the immediate neighbors
were never seen together with the proposed B in between. Two new sides means
neither adjacency to B occurred anywhere in training, with order respected. Use
all eligible source words, one reproducibly selected placement per word per
condition by digest of row and index. A word can enter several checks. Never
replace a proposal on the basis of its context.

| Check  | Positions        | Minimum inclusion | Minimum shared | Required novelty |
| ------ | ---------------- | ----------------: | -------------: | ---------------- |
| full95 | All signed       |               95% |              1 | New frame        |
| near95 | Immediate signed |               95% |              6 | New frame        |
| both95 | Immediate signed |               95% |              1 | Two new sides    |
| deep80 | All signed       |               80% |            101 | Two new sides    |

The target is at least 95% grammatical in each named finite inventory. Review
the **entire** inventory in each case. Count only unequivocal failures against
the claim when falsifying it. A census distinguishes every departure beyond 5%
in its own population without sampling error. It cannot establish a
language-wide rate. Do not pool the four. Report the distinct counts for
sources, destinations, documents and repeated contexts, as well as the result
when both original readers agree on failure. A high count caused by one
destination is evidence about the selection procedure, not about many
independent word relationships. Check sensitivity to the most frequent
destination and individual source documents. Do not infer success in empty
regions of the evidence table.

Use two independent blind grammatical readers for each changed text. No source
answer or method disclosed. Mix in 120 unchanged controls from the same eligible
sentences, with no labels visible. Judge the construction as written. Meaning
and factual accuracy are irrelevant. Reconcile splits by a separate lead reading
without method or votes. An unchanged source counts as correct by the study
convention. Report control judgments independently. Treat this as a stress test
of an operational claim. Subsequent comparison and replication designs will be
recorded separately.
