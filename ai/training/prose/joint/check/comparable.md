# When rearranged words would also change the answer

We designed this check after the [all-orders comparison](follow.md) on the
development set. There, of 3,922 changes that admit an alternative preserving
the known ending and X, the ordinary order had 683 correct first choices. One
uniform alternative per prompt would give an expected 629.746 correct. However
the alternative met the writing condition at only 1,156.970 openings on average.
Every ordinary order had to meet it, by the selection of the sample.

Use the same arrangements with the same ending through W+1 and the same
independently selected X at d. Select those for which **both** orders pass and
**both** change the choice of One. Consider three nested groups.

1. The two changes suffice.
2. Also require the same K and F.
3. Also require the same number of votes for the winning Mass, number of
   surviving occurrences, tie indicator and number of available Masses.

Keep the original order out of each group of alternatives. For each opening,
score the ordinary next Mass and the mean result of choosing one alternative
uniformly, with the original author's next Mass as reference. Score One on the
same openings. Count openings where at least one alternative would choose
another word. Separately compare the original with just the choices different
from the original, both weighting by order and counting each distinct
alternative Mass equally. Repeat for first eligible opening per article within
each group and comparison.

The source changes are still a sample from openings where ordinary order moved
the choice away from One. The stricter comparisons should reveal how much
information about the original choice remains when alternative choices have
similar support in the paper's
[aligned Collections](../../../../symbols.md#alignment-of-collections). They may
also leave very few distinct cases. We know no author answers for the rearranged
prompts. This diagnostic cannot establish the Meaning of an alternative or that
any rearrangement makes sense.

By construction a correct One reply makes **both** changes wrong. When One is
wrong the ordinary and alternative changes can both gain by choosing the same
word, one can gain at the other's expense, or both can still miss. Counting only
rivals with a different Mass excludes simultaneous gains. In that comparison a
count for the ordinary order is a win over every retained rival at the same cut.
A count for an alternative is a loss for ordinary order. Neither type includes
ties where both miss. An author choice outside both alternatives still counts in
the denominator.
