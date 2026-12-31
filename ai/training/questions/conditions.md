# What earlier word makes a position possible?

Consider two new inputs that differ in their first word. These are actual
outputs with capitalization and punctuation spacing restored.

| Input                                       | Reconstructed statement                         |
| ------------------------------------------- | ----------------------------------------------- |
| Do you see anybody near the old turbine?    | You see **somebody** near the old turbine.      |
| Don't you see anybody near the old turbine? | You don't see **anybody** near the old turbine. |

Here is one way to discover the difference with the paper's
[signed positions](../../symbols.md#4-combining-the-matrices).

## Align a second time

Count training rows with one word from the [discovered family](family.md). For
each earlier Mass, does `any` or a member of its family follow it at least three
times, and **more than twice as often** as the `some` and `no` families
combined? Here we retain only the sign of the distance. Several occurrences of
the same earlier Mass count as one row.

Our first count suggests `see` permits `any`. It would keep `anybody` in
**both** statements above.

Now consider the position of `see` relative to the other Masses with that
property. Count again, moving from Start only through the first of those Masses,
inclusive. In the second example `don't` is the first, so `see` no longer gets
credit for being followed by `anybody`. What happens when we do this across the
corpus?

| Earlier Mass | Before, any | Before, other | After, any | After, other | Still qualifies? |
| ------------ | ----------: | ------------: | ---------: | -----------: | ---------------- |
| don't        |       3,994 |           270 |      3,963 |          263 | Yes              |
| didn't       |       3,683 |           162 |      3,629 |          157 | Yes              |
| not          |       1,570 |           271 |      1,448 |          265 | Yes              |
| tell         |         748 |           294 |         61 |          275 | No               |
| see          |         624 |           190 |         77 |          181 | No               |
| without      |         346 |           167 |        272 |           38 | Yes              |
| hear         |         167 |            51 |          7 |           50 | No               |

The first pass found 405 anchors. The second retained 180 and added two.
[All counts](anchors.tsv) show how often each qualified. This changes a decision
about the position of `any` using what we just learned about the positions of
**other words**.

## Which beginning needs this support?

Repeat the same process independently for `some` and `any`, with each End. Use
the new set of anchors to check the complete earlier span of each training row.
Test a simple restriction. Regard support as necessary if present in a majority
of the rows with that beginning and a minority of the rows with the other two.

| Target    | Beginning | Rows with support | Other family rows with support | Require support? |
| --------- | --------- | ----------------: | -----------------------------: | ---------------- |
| Statement | some      |     10,846/27,035 |                   2,782/44,902 | No               |
| Statement | any       | **18,456/21,562** |               **1,937/50,375** | **Yes**          |
| Question  | some      |       1,578/3,482 |                      432/6,584 | No               |
| Question  | any       |       5,388/6,245 |                    1,996/3,821 | No               |

Only one row passes. In a proposed statement, if the `any` word **lacks**
earlier support, change its beginning to `some`. Otherwise preserve the original
choice. This asymmetry comes from the counts plus our choice of criterion. For
questions with `any` the last fraction is just above half.
[Changing thresholds](conditions.tsv) can change that decision.

We designed this procedure after inspecting the [previous errors](family.md). On
the earlier 466 agreed statements it got 421, against 405 for the first count.
Among 422 reachable choices it missed just one. We then fixed the
[replication plan](conditions-plan.md).

## New requests

The 1,520 requests include 1,200 untouched Tatoeba development group winners,
160 PG-19 questions and 160 alterations. The training counts are still just from
Tatoeba. Development had supplied 160 earlier examples for other experiments. We
excluded those groups. Twenty new AI agents supplied two separate references per
request. Each saw only assigned opaque IDs, prompts and
[the existing instructions](guidelines.txt). The two members of an intervention
went to different writers.

| Input → requested form              | All | Agreed | Keep | Always exchange | Earlier signed positions | First count | Second count | Reachable |
| ----------------------------------- | --: | -----: | ---: | --------------: | -----------------------: | ----------: | -----------: | --------: |
| Tatoeba `any` question → statement  | 570 |    554 |   34 |             464 |                      391 |         470 |      **493** |       498 |
| PG-19 `any` question → statement    |  89 |     85 |   19 |              53 |                       53 |          66 |       **68** |        72 |
| Tatoeba `some` question → statement | 150 |    144 |  133 |               0 |                      104 |         133 |      **133** |       133 |
| Tatoeba `some` statement → question | 160 |    154 |  117 |               0 |                       39 |          54 |      **117** |       117 |
| Tatoeba `any` statement → question  | 160 |    147 |  133 |               0 |                      104 |         133 |      **133** |       133 |

Every rule wrote on every row. Both writers declined 0, 0, 3, 5 and 11 in these
five groups. Reachable counts cases where **either** spelling would match both
writers with the rest of the output held fixed. The 56 misses beyond reach in
the first row can include other word changes or misplaced movers. For example,
on a new question about a mechanic, the procedure wrote
`the mechanic hidden has something in the red toolbox .` Changing the family
word could never fix the position of `has`.

- The second count saved 31 correct retentions in the first row and spoiled two
  correct exchanges. It gained 23 and lost none against the first count. It
  matched 495/570 answers from each writer separately. CK's inputs account for
  309/339, other contributors 184/215. On the 294 agreed inputs absent as
  stretches and beyond a one-word edit of training, it got 258 and exchange
  got 243.
- The books contributed 89 eligible questions with `any` after removing Tatoeba
  repetitions and earlier passage exclusions, from 28 books. On these the second
  count saved 15 retentions and lost no correct exchanges. It beat the first
  count by four gains against two losses. Three books supplied 31 of 85 agreed
  responses. On 75 agreed inputs passing the same check for approximate
  repetitions, it got 59.
- A stronger minimum of 50 occurrences instead of three gave 494 and 67 in the
  first two rows. Requiring triple instead of double support gave 491 and 67,
  but also led to false changes that reduced the last row from 133 to 65.
  Dropping CK from the **position counts** gave 494 and 68, but also reduced the
  last row to 62. This control keeps the original graph. Its discovery is itself
  sensitive to CK. The [complete results](repeat-scores.tsv) include the other
  231 requests without a family word.

## Is changing the first word enough?

A repeated difference between the initial words inside and outside the statement
anchors is `n't`. The [procedure](conditions.py) finds this by requiring a
common extension on at least three distinct movers. Twelve pairs qualify. We
changed the initial mover to its extended form in 160 questions, keeping the
entire remainder fixed. The new arrangements were absent throughout Tatoeba as
complete rows. Some are unnatural.

Both writers agreed on both members of 158 pairs. Only 124 pairs were reachable.
The following counts on the same 158 require both reconstructions to be exact.

| Rule                                             | Both exact |
| ------------------------------------------------ | ---------: |
| Keep the family word                             |          3 |
| Exchange it                                      |          0 |
| Earlier signed positions                         |         71 |
| First count                                      |        117 |
| Second count                                     |    **122** |
| Check only the initial question word for support |        121 |

The [paired results](repeat-pairs.tsv) mostly measure a difference visible at
Start. In the altered arm alone the first and second counts gave identical
answers. The 22 differences between the initial-word shortcut and the second
count all concerned the word immediately after the opener, and neither procedure
was exact there. On the 554 natural agreements the second count beat this
shortcut by eight gains to two losses. That is a small difference.

The [next experiment](separate.md) keeps the initial word fixed in every pair.
It also asks whether keeping **every** Mass fixed while moving just one can call
for different answers.
