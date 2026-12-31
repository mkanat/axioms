# How many levels can recover a bag of rows?

This is a constructive follow-up to the
[count collision bound](../equivalence/README.md), whose results we know. No
test answers or predictive claims. Use the paper's signed position observations,
including repeated positions to retain lower orders, without adding Start or End
to the counts. A joint observation of order k includes k positions anywhere in
one row. Ask for the bag of nonempty rows with exact multiplicities, discarding
order and source numbers.

1. Give a procedure that starts only with those relative counts and an observed
   alphabet, then recovers every row whenever the row count R is below
   $2^{k-1}$. Test it on exhaustive tiny bags, with unequal lengths, duplicates
   and repeated Masses. No access to the original row grouping during inversion.
2. Measure a sufficient depth for real rows, without building enormous joint
   tables. Use all training rows of
   [Brown, Books, WikiText](../../corpus/README.md) and
   [Tatoeba](../../corpus/tatoeba.md) separately, case folded with punctuation.
   This is a **certificate** simulation. It can use the original rows to find
   and verify possible steps cheaply. It cannot stand in for actually building
   joint tables or timing their inversion.
3. Start with pair counts. Whenever some Mass occurs exactly once in the
   remaining bag, read that entire row relative to it and subtract its
   contribution. Then use counts through order three. Find a position and Mass
   shared by exactly one remaining distinct row type regardless of copies.
   Absolute two-position counts suffice to read that row and its multiplicity.
   Remove all copies and repeat. At order four try pairs of absolute positions,
   then at order five triples, and continue to the extent feasible, stating
   whether we exhausted a level. Use only positive Mass labels to form the keys.
   The absence of a key that lets this particular procedure advance is not an
   information lower bound.
4. Report cumulative recovered rows and remaining types at each order and the
   cost of the simulation. Cross-check simulated steps with a count-only
   implementation on small inputs. Distinguish missing source or document IDs
   from a uniquely recoverable bag. The availability of enough counts for exact
   inversion would leave predictions on new rows entirely open.
