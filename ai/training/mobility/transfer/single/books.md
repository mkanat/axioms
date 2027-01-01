# Can two reciprocal choices identify an exception?

The development comparison is complete. A single directional winner often covers
many more positions than the source. Before obtaining any book grades, try
requiring agreement in **both** directions and on **two** views of Position. No
part of a book chooses a replacement. Use the Brown-only training maps with
digest tie breaks throughout. We have seen the word pairs and the sizes of their
training intersections.

Require that A selects B and B selects A by intersection over union, both on
immediate signed positions and on complete ordered neighbor pairs. Require at
least 20 occurrences of each and at least five different shared complete pairs.
This leaves 23 unordered pairs. Also test the subset with an immediate score at
least 0.20 and a complete-pair score at least 0.075. Split each stratum
alternately into discovery and replication by digest of the unordered pair. In
discovery also measure the user's three suggested pairs in both directions
regardless of training scores. They have no influence on either rule.

For discovery take the 91 PG-19 development and test books remaining after the
[long overlap screen](../../../corpus/overlap.md). For replication use the first
1,000 books by digest of ID in the PG-19 training partition after the first 200
million tokens, dropping books crossing the cutoff. This is a separate book
pool. No PG-19 book was used to learn these maps. Avoid exact repeated rows
within and across the two panels, and exclude any original row present in Brown
training. Use whole supplied paragraphs of 6–45 tokens that begin with a capital
and end with terminal punctuation. Require the word internal and **at least one
immediate signed position of B unseen** in Brown training. One use by digest per
book and direction. Count positions before restricting, all eligible directions
and books, and both new sides separately. A book can contribute more than once
across directions. Weight designated uses equally and also report direction and
book sensitivity.

Review every designated discovery use. Test the overall rule and the stronger
subset on the remaining **word pairs and books** in replication. For a separate
question about repeating a particular known transfer, take up to three
individual directions among discovery rule pairs with at least 20 uses and at
least 95% grammatical. Rank by most passes then fewest nonpasses then digest.
Retest each on the new books. This selection uses grammar only to choose which
individual hypotheses to recheck, never to train the rule. The illustration
pairs are ineligible.

In each of these at most five replication inventories use a separate uniform
digest ordering without replacement. Choose the first of 100, 150, 200, ... or
the whole inventory giving at least 90% exact power **both** to refute 95%
grammaticality at 10% definite failures and to support better than 95% at 1%
nonpasses. Use one-sided hypergeometric tests with 0.05 / 10 per tail. For
rejection count only definite failures, with at most floor(0.05 N) allowed under
the null. For positive evidence count every uncertain as a failure, with at
least ceil(0.05 N) nonpasses under the null. Use the least extreme integer
satisfying the alternative, with ceil(0.10 N) and floor(0.01 N) as the
respective integer failure counts. Do not claim a direction is reliable outside
this pool. Show sensitivity to original reader disagreement and mix in unchanged
controls. A small census can resolve the finite question exactly but says little
about new books.
