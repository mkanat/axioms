# Which input changes the answer?

These checks compare open responses already issued for individual passages. The
writer gets no other member of a comparison, no list of possible responses and
no knowledge that a comparison will be made. We look at situations where **two
different lexical words** should follow the very same target opening.

## Change only the target training edition

Give the same complete source and the same target opening to two writers. Each
studied a different second edition with that source edition. Compare at the
first divergence of the two references, requiring at least one token in common
at the beginning. Take all unordered pairs of the five possible second editions
for each source edition. The [design](plan.md) allows many comparisons sharing a
passage.

For instance, the asv source of Job 28:16 starts

> it cannot be valued with the gold of ophir

Give both writers only `it` from the desired wording. The writer using bbe
produces `may not be valued with the`. The one using web produces
`can't be valued with the gold`. Both recover their next six positions. The
length of the exchange at `cannot` affects how much of the rest fits.

| Condition                               | Comparisons | Strong differs | Both next words right | Words reversed | Both sixes right / possible |
| --------------------------------------- | ----------: | -------------: | --------------------: | -------------: | --------------------------: |
| All                                     |     107,464 |         43,799 |                20,002 |            214 |             3,105 / 104,936 |
| Both words absent from all visible text |      26,762 |         11,095 |                 1,862 |              9 |                293 / 26,207 |
| Also clear of prior overlap             |      22,998 |          9,198 |                 1,293 |              6 |                183 / 22,476 |

The clear condition applies the [eight-word overlap screen](results.md) to the
entire address in all six editions. Compare with other ways of using that same
information on these 22,998 cases.

| Writer                                                 | Both words right | Words reversed | Both sixes right |
| ------------------------------------------------------ | ---------------: | -------------: | ---------------: |
| Align and copy                                         |                0 |              0 |                0 |
| Use only the target edition, one position at a time    |              800 |              9 |                0 |
| Compare immediate neighbors in each edition separately |              237 |              0 |                5 |
| Substitute paired words                                |              461 |              0 |               23 |
| Strong                                                 |            1,293 |              6 |              183 |

Some target editions have very characteristic wording. Even target text alone
does fairly well on the first word. A change of edition can be enough to signal
a grammatical form.

## Change only the supplied passage

Now keep both training editions fixed. Take target texts with the same first two
positions. Form disjoint pairs in fixed digest order within each opening and
target edition. Require different source texts and different lexical targets in
position three.

For Job 33:16 and Job 36:9, the asv inputs begin
`then he openeth the ears of men` and `then he showeth them their work`. Given
the same web beginning `then he`, Strong writes `opens the ears of men ,` and
`shows them their work ,` respectively. Both agree with all six positions.
American Standard and World English have
[a close historical connection](../../corpus/editions/README.md).

| Condition                                       | Comparisons | Strong differs | Both next words right | Words reversed | Both sixes right / possible |
| ----------------------------------------------- | ----------: | -------------: | --------------------: | -------------: | --------------------------: |
| All                                             |      33,175 |         31,641 |                10,778 |             18 |              1,291 / 32,960 |
| Both words absent from both sources and opening |       6,710 |          6,364 |                   725 |              6 |                  91 / 6,641 |
| Also both clear of prior overlap                |       4,579 |          4,352 |                   370 |              3 |                  49 / 4,529 |

On the last subset, target-only responses cannot differ. Comparing immediate
neighbors in the two editions gave 169 pairs right and five pairs of sixes.
Paired words gave 253 and 17. See [the test counts](results/test.contrast.tsv)
and the [repeat without punctuation](results/test.words.contrast.tsv). In the
latter, 1,444 of 26,596 clear comparisons changing the edition and 396 of 4,802
changing the supplied passage had both words right.

## Cross both changes

This [additional comparison](crossed.py) was designed **after** the preceding
test. It consists entirely of the same issued forecasts. Take two different
source texts from a single edition. Require two other target editions to diverge
from one another at exactly the same opening for both source texts. Require both
addresses clear and the four following words distinct and absent from the entire
union of the two sources and the opening.

For two bbe passages and the shared opening `and joshua`, the writer supplied
all four intended words.

| Start of supplied passage                               | asv training | ylt training |
| ------------------------------------------------------- | ------------ | ------------ |
| Joshua 10:41, `joshua overcame them from kadesh-barnea` | smote        | smiteth      |
| Joshua 24:1, `then joshua got all the tribes`           | gathered     | gathereth    |

In this example the paired single-word control also got all four right.

| Writer                 | All eligible quartets | At least one lexical token in opening | One per set of four spellings | No address repeated |
| ---------------------- | --------------------: | ------------------------------------: | ----------------------------: | ------------------: |
| Eligible               |                47,456 |                                47,237 |                        17,442 |                 564 |
| Independent neighbors  |                    11 |                                    11 |                             1 |                   1 |
| Paired words           |                    17 |                                    17 |                             6 |                   1 |
| Literal origins only   |                    88 |                                    85 |                            22 |                   3 |
| Strong                 |                   145 |                                   138 |                            30 |                   3 |
| Single witness allowed |                   209 |                                   203 |                            37 |                   2 |

The last two selections are separate. Sort the quartets in a fixed digest order.
Keep just the first of each unordered set of four required words, or keep a
quartet only when neither verse number has appeared in a retained one across any
edition. A common opening can be punctuation alone, hence the additional lexical
check.

Among all 47,456 quartets, Strong issued four distinct lexical words in 9,994.
Only 147 contained the right set of four. Of those, 145 assigned all four
correctly. There were no full swaps of the two sources, editions, or both.
**None of Strong's 47,264 opportunities for four exact sixes succeeded.** The
small counts with disjoint addresses are a reason for caution about both the
scope of the effect and differences between methods. See
[all comparisons](results/test.crossed.tsv).
