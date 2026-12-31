# Is knowing X already enough?

The [primary comparison](plan.md) restricts both writers to earlier examples in
which X has a proposed partner Y. It tests **moving the neighboring words**. The
following check tests **requiring Y**. Perhaps X alone already locates the
appropriate examples. Perhaps the same X is associated with several Meanings.

This supplement follows the small rehearsal. It precedes all full evaluations of
the writing rules. Full discovery had finished and the count of elected partners
was known. The writer still had no observations from R in the full corpus and no
lexical judgments.

## Same question, different examples

Use the threshold selected in [the writing plan](plan.md). Take whole
descriptions from Start. Keep every choice made by the primary writer through
the point at which it selects which X and Y to use. This includes the actual
position of X in the supplied paragraph. Treat it as a very strong hint. The
writer that gets only X at the next step has already benefited from the search
over the dictionary.

[Return](admit.cpp) to the training articles in R. Require a unique X in each
earlier paragraph. Compare these five populations.

| Name                | Which articles can supply a reply?                                                                                                         |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| source              | Every eligible earlier example with this X                                                                                                 |
| omissions           | As above, keeping only those where none of the words of X is in the earlier description, and none of Y's words is in the earlier paragraph |
| partner             | As for omissions, also requiring a unique occurrence of Y in the earlier description                                                       |
| same_amount         | Evenly spaced articles from source, as many as in partner                                                                                  |
| omitted_same_amount | Evenly spaced articles from omissions, as many as in partner                                                                               |

Match the number of articles separately for each X and Y. For n articles from a
group of m, take zero-based indices floor((j + ½) × m / n), where j runs from 0
through n − 1 in article order. This preserves a spread over the corpus. It
gives no assurance about balance over topics or wording. It also matches the
size of the example pool before choosing the closest examples. The number at
maximum outside agreement can still differ.

For every population, vote on the entire description as supplied and also try
the same moves as in the primary writer. An earlier description can now include
the Masses of X. When determining transportable positions, exclude positions
_inside_ X. Require byte equality between the partner replies with movement and
the original primary replies, including all passes.

This is a test of which earlier examples should be **admitted to the vote**. If
the source writer wins, that can be because the partnership is inappropriate or
because filtering loses precedents with better surrounding agreements. Compare
the two groups of equal size for a check on how much the number of examples
matters.

## Does the current context confirm the choice?

The rehearsal offered 990 scorable primary replies. Requiring Y gave 44 exact
matches, compared with 104 from source and 74 with equally many examples from
source. This prompted three supplementary [choices](admit.py), made using only
the observed positions and counts. Begin with the reply from source. Switch to
the partner reply in each of the following circumstances.

- The strongest outside agreement including both the sum and the shorter side
  can still be attained after requiring Y.
- In addition, at least two examples agree on the winning reply there.
- Instead of the preceding condition, among examples at the strongest outside
  agreement more than half meet the requirements for partner.

Run these choices separately for the votes with and without movements. Retain
the original primary comparison, whatever the result of these changes.

## Checks on interpretation

[Count](agreement.py) the presence of Y in the published description, at the
predicted position or anywhere, and the corresponding appearances of Y in the
source writer's answer. Separating articles according to whether Y actually
appeared is retrospective. Such counts help attribute errors but cannot inform
the choice. Compare the [independent assessments of Meaning](../checks/) only
after issuing answers. Take the elected arms of the inventory, rival and
exchange samples separately. For each sample report the count of represented
partnerships, articles and outcomes where both readers saw a close connection,
where both marked interchangeable, and where the joint close criterion failed
including uncertainty. The first two measures overlap. The readers judged
expressions in isolation. They could have chosen different senses from those
intended in a given article.

## Repeated answers and partners

One pattern dominated the [reverse rehearsal](../intervals/plan.md). Of 398
issued phrases, 383 came from "species of" paired with "the family". A high rate
across articles might say little about how different partnerships behave.
Preserve [these additional cuts](breadth.py) on whole answers and on reverse
phrases. Consider just the first issued case per partnership or the first case
per complete proposed reply. Also omit the most frequently used partnership, or
omit the ten most frequently used partnerships. Count only articles with both
original rows and order by increasing article ordinal. Break ties in frequency
by alphabetical order. No cut replaces the full set of comparisons. Newness of a
proposed description is tested even when the description is wrong.
