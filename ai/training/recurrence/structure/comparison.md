# A development contrast between the two closest comparisons

The [plan](plan.md) asks about both keeping the smallest change and keeping the
most matching positions without regard to internal length. In the development
report, Nearest gives 27,318 and Ends gives 27,339 exact sixes. The difference
is only 21. The report also includes the group where the smallest change has
width zero.

| Development, six tokens available |    Cuts | Nearest |   Ends |
| --------------------------------- | ------: | ------: | -----: |
| An exact P at a qualifying site   |  68,077 |  15,583 | 15,183 |
| Other eligible openings           | 166,088 |  11,735 | 12,156 |

If the training row contains all of P with extra tokens in its middle, Ends can
give it the same status as a row with no extra tokens. On these data, given an
exact P, it pays to require it. If no exact P is available, keeping the matching
flanks and letting the intervening Collection have its own length looks more
promising.

Before reading the held-out closest-site results, record the implied comparison.
With an exact P at an aligned training site use Nearest, otherwise use Ends.
This means 27,739 exact sixes on development. At each horizon take the total for
Ends, subtract its count on the `exact` row, then add Nearest's count on that
same row. All other openings retain the suffix answer as before. Call the
combination **Exact first**.

This additional reading of the existing tables comes after the original plan.
The held-out runs of the closest comparisons are in progress, with no output
file yet. We have seen some test outcomes from the parent study and the
full-passage check. We have no held-out counts for either closest method.
