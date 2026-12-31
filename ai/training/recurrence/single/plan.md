# Can a single long match explain the gain?

The [parent experiment](../README.md) and [Exact first](../structure/README.md)
already have published test counts in this tree. We next learned that dropping
the requirement of three supporting articles can substantially strengthen a
literal writer. The [independent replay](../../prose/literal/prior.py)
reproduced the old three-article decisions at every cut and wrote out both
versions. We have now compared development results using a minimum of one
occurrence, before inspecting the new test scores. This is a follow-up on a
reused split. The writers do not get the author's continuation.

## Comparisons

One and Three use the longest Collection at the end of the visible opening found
in training at least once, or on at least three pages, respectively. They keep
the most frequent whole answer at that width, resolving ties by earliest
contributor. [Exact first](../structure/exact.md) aligns separated Collections B
and C after a possibly variable opening X. Call the number of matching positions
from the two ends of the intervening passage, **including** B and C but
**excluding** X, L. This uses the same maximization and preference for an exact
passage as before. Call the width of One's contiguous match W. A return is a
winning whole vote with a position inside X (even a partial X).

On development, among 2,798,816 cuts with six real tokens ahead, Three gave
168,920 exact continuations and One gave 197,940. Use One elsewhere and vary
when we take Exact first on the original eligible openings.

| Use Exact first when                     | Exact sixes |
| ---------------------------------------- | ----------: |
| Always                                   |     200,654 |
| Its vote returns X                       |     200,124 |
| Its vote returns X and has ≥2 supporters |     199,587 |
| L ≥ W                                    |     201,407 |
| L > W                                    |     200,310 |
| **L > W or the vote returns X**          | **201,597** |

The last line is the primary follow-up rule. A strong literal alternative can
win at equal lengths. We still want to try a return in those cases, since a
literal writer cannot propose a previously unseen continuation. Use the
cut-by-cut paired difference against One. Also check the same switches with a
literal vote and an exchange made only after the vote. These controls **use the
moving rule's decision about when to switch**. We added them after the
development comparison, before the test comparison. Contrast the three matched
writers without any such selection at every eligible opening too. For the
earlier Prefer rule, keep the old decision about moving, change only what
supplies the other replies. Reproduce the Three comparison.

Count exact next positions including End, then exact runs of two, three and six
tokens with that many real reference positions available. The primary measure is
six. Report first disagreements, six-token gains and losses and pages with a net
gain or loss. Keep the earlier screen excluding any introduction duplicated
wholly or for 32 positions in training, including article bodies. The `new` rows
here screen sixes against introductions only. The existing independent
[whole-article checks](../structure/README.md) are more demanding for novelty.

The [table](dev.txt) also reports choosing by column, including the same width
comparison applied to a column vote, and keeping the original Prefer calls
before taking Exact first. These are secondary, as are any further breakdowns.
Hold each rule fixed across all test pages.
