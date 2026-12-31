# Which movement belongs to the whole Collection?

An early failure was to move `has` in **My cousin who has just moved back will
visit the twins.** The whole opening can contain a word which moves to Start in
other sentences. Here we need to move `will` past that whole opening.

We explored multiple boundaries and window sizes on the training text and
earlier controls. This led to the following search in
[interior.py](interior.py). It extends
[alignment by Mobility](../../symbols.md#alignment-by-mobility).

1. Look for openings A of two to four words that have been followed by a
   previously discovered mover in training. Restrict the new search to openings
   whose **first word alone** was never seen exchanging places with two
   different Masses. This is the meaning of “unfamiliar” here.
2. For each word K, how many distinct A begin rows of the form `A K H …`, where
   H is the first mover and has at least one word after it?
3. For how many of these A do we also see `A K H … J …`, where J is the next
   mover, at least one word comes between H and J, and at least one word follows
   J? Require a majority and at least five distinct A in this second set.
   Exclude words already part of the [checked spelling pairs](challenge.py).

| K with majority and at least three supporters | With gap | All A | Result                     |
| --------------------------------------------- | -------: | ----: | -------------------------- |
| who                                           |       38 |    43 | Keep                       |
| that                                          |       33 |    62 | Keep                       |
| which                                         |        5 |     5 | Keep                       |
| know                                          |        6 |     9 | Already in a spelling pair |
| ecosystem                                     |        3 |     5 | Too few                    |

Thus the words that identify the new intervals came from applying an earlier
discovery about Mobility to a second set of positions. Count each A once even
when many rows share that opening. The particular cutoffs are experimental
choices. A word near the cutoff may disappear if the sample changes.

A later stability check reran discovery after removing CK. `who` and `that`
survived, while `which` fell to 3/3. Removing the same number of random rows
instead kept `who` (23/28), left `that` at exactly half (20/40), and admitted
`mary` (6/9). With shuffled End marks only `which` of the original three
survived, alongside eight other words. The full-data list is a useful clue with
substantial sample dependence. Run `python3 -m ai.training.questions.interior`
to check these counts.

## Move the second word or the first?

Use any of these three K occurring after at least two words and before the first
mover. Permit more words between K and that mover and allow the resulting
Collection to extend farther than in the search. If the first and second mover
have a gap, select the second. Apply the same word changes as before. This is
`inside`. The `limited` version first checks that the opening is unfamiliar, as
it was in the discovery procedure.

After fixing this [plan](revision-plan.md), we inspected
[48 new pairs](series.tsv) from two independent authors. Here is one pair and
the output from `inside`, with capitalization restored.

| Statement                                                | Question                                                 |
| -------------------------------------------------------- | -------------------------------------------------------- |
| My cousin who has just moved back will visit the twins.  | Will my cousin who has just moved back visit the twins?  |
| My cousin will visit the twins who have just moved back. | Will my cousin visit the twins who have just moved back? |

The opening includes the extra words only in the first member. Both questions
need to choose the same moving word. The authors were asked to contrast the two
placements and vary the words in them. This targets a specific hypothesis about
English. A normal stream of English will have different proportions.

| Rule                                 | Inside / 48 | Later / 48 | Both / 48 |
| ------------------------------------ | ----------: | ---------: | --------: |
| Previous `again`                     |           0 |         43 |         0 |
| Select earliest available mover      |          11 |         47 |        11 |
| Select last available mover          |          47 |         11 |        11 |
| Select second when the interval fits |          36 |         43 |    **32** |
| Also require unfamiliar start        |          32 |         43 |    **32** |

The 32 successes include 12/16 pairs with `who`, 10/16 with `that` and 10/16
with `which`. A later diagnostic found that the 11 pairs solved by the first and
last controls had one recognized mover, with `had` missing from the learned
inventory. `inside` missed those pairs. On the other 37 pairs, both members had
two recognized movers, and `inside` succeeded on 32 compared with zero for those
controls. All 79 exact questions and all their changed beginnings were absent
from training. Returning a word to its original position was harder. The
original procedure got 4/96. Requiring a gap and using the position of the
following word relative to the moved Mass reached 29/96. Evidence from the
following word relative to all frequent movers, without the gap, gave 34/96. See
[the scores](series-scores.tsv) and
[the subsequent position test](placement.md).

## The same sign has more than one use

We took fresh Tatoeba statements satisfying this same two-movement screen,
separating first words familiar in the sense above from unfamiliar ones. Two
blind AI writers per row supplied the opposite forms. Of 86 unfamiliar and 462
familiar candidates, we selected 80 of each. Both writers declined three of the
unfamiliar rows, and disagreed on two more. All methods proposed questions on
all 160 rows.

| Rule                                 | Unfamiliar / 75 | Familiar / 80 |
| ------------------------------------ | --------------: | ------------: |
| Previous `again`                     |              18 |            73 |
| Also guard spelling and joined forms |              24 |            73 |
| Select earliest available mover      |               5 |             2 |
| Select last available mover          |          **42** |             0 |
| Select second when the interval fits |              41 |             1 |
| Also require unfamiliar start        |              41 |        **73** |

One success is
[The time that has passed will never come back.](https://tatoeba.org/en/sentences/show/13522832)
(carlosalberto). The rule crosses `has` and moves `will`. But in
[I suspect that Tom is anxious to do that.](https://tatoeba.org/en/sentences/show/6675981)
(CK), the same search removes `do` from near the end, yielding
`do i suspect that tom is anxious to that ?`. The earlier rule had kept that
`do` and added a new one at Start. Both examples are from
[Tatoeba](https://tatoeba.org/),
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/).

The familiar group is concentrated. CK wrote 73 of its 80 rows. Two repeated
two-word openings account for 28 and 20. Among the other seven rows, `inside`
succeeded on zero and `limited` on six. Outside CK in the unfamiliar group,
selecting the second got 27/40 and the last 28/40. A simple last-mover control
is competitive there. The controlled pairs give stronger evidence for
sensitivity to where the extra words occur.

## Two further strata

The [same panel](revision-scores.tsv) had another 160 questions after an
unfamiliar opening and 160 statements beginning with a joined word. For the
former, 151 had matching references. When putting H back, we tried all interior
positions, favoring the ones where the following word could undergo a relevant
spelling change. Then prefer words which most often occur after a frequent
mover, as a fraction of all their occurrences, requiring three such positions.
This reached 97/151, up from 82. Preferring openings whose two endpoints match
an observed opening before a frequent mover reached 100.

The joined group, drawn in the same ranking after excluding earlier
disagreements, contained **no** first-versus-second-pass differences. Both got
143/153. This made the comparison uninformative. We drew a
[fresh set beyond the earlier cutoff](placement.md) to test it again.
