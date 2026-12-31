# What earlier paragraphs changed on development

The [main plan](plan.md) specified the two direct selections before we saw their
full development scores. We used those scores to design the additional
[placement and repetition tests](follow.md), [column comparisons](ballots.md)
and [later-word comparisons](clues.md). This page records the evidence used in
that process. The [paired scores](results/dev/scores.tsv) give counts for each
comparison on a shared denominator. The [replication guide](reproduce.md)
identifies the full tables and commands.

Here **next** counts a correct first Mass, including immediate End, across all
34,488,176 nonempty openings. **Six** counts an uninterrupted run of six real
positions, available at 31,573,483 cuts. **Through** also counts the 2,914,693
shorter remainders, where every position and the End must agree. All changes
below are net counts of exact hits unless otherwise indicated. Punctuation,
numerals and formula fragments count as positions too.

## What did the article supply?

Use the chosen direct column rule. At each cut, take the indicated local source
if its widest alignment is positive and at least as wide as the best training
alignment. Otherwise keep the One training answer. U supplied the full requested
number of real Masses on every development paragraph.

| Article source                            |  Eligible |     Next |     Six | Through |
| ----------------------------------------- | --------: | -------: | ------: | ------: |
| Earlier paragraphs E                      | 2,028,070 | +225,504 | +66,187 | +69,630 |
| Visible opening P                         |   569,277 |  +59,390 |  +9,970 |  +2,165 |
| Joint J                                   | 2,353,986 | +274,243 | +74,241 | +73,645 |
| E with alphabetic words shuffled S        | 1,001,521 |  −91,907 |    −702 |  −2,132 |
| Same length of unrelated training prose U |   423,606 |  −29,160 |    −105 |  −2,642 |

J improved on P by 214,853 next positions and 64,271 sixes. J also improved on T
on the 14,742,552 interior openings by 102,274 next and 28,225 sixes. Filtering
paragraphs with a whole or 32-position match in training or earlier in the
article retained 29,258,989 sixes, with 49,692 gains and 2,970 losses. Even when
the next spelling was absent from training, J got 1,082 of 8,186 right if that
spelling last appeared in E. Under the fixed pair rule, letting a P witness
participate with only one visible follower gave 219 additional next hits in J
and 225 in P alone.

The article gains rely heavily on copying. Of 79,057 newly correct sixes against
T, 50,104 were absent from T. Every one was present in E or P. Among the
31,244,054 real sixes absent from both E and P, the direct J replacement was
incapable of recovering a six. It lost 3,926 sixes there while gaining 200,233
first positions. See the [issued replies](results/dev/returns.tsv).

The 74,241 net improvement on six real positions came from 6,199 articles up and
1,060 down. The top ten positive changes totaled 7,518. For through-End, J
helped 6,820 articles and hurt 6,957, despite a gain in the pooled count. Each
article can contribute many highly overlapping openings.

## Retain the next column's evidence

If article words select a training row, keeping only that row for subsequent
positions can be costly. Among rows with maximum +1 support, keeping those
beginning with the widest Collection already in J (`J-phrase`) gained 43,210
next and lost 33,416 through. A second procedure uses the visible article to
decide a tied column, then restores **all** rows with that winning Mass before
advancing. All these proposals have a training witness. Only the source of the
decision changes.

| Tie decision, compared with One column           |     Next |     Six | Through |
| ------------------------------------------------ | -------: | ------: | ------: |
| Collection within proposed text, `J.ballot`      |  +45,245 |  +7,542 |  +6,600 |
| Let it reach into the visible opening, `J.frame` | +121,439 |  +8,212 |  +8,032 |
| Article count of the Mass alone, `J.any`         | +190,786 |  +7,079 | +10,093 |
| Training count alone, `T.any`                    | +166,173 |  +3,008 |  +3,969 |
| Frame, then training count, `J.global`           | +204,270 |  +9,751 | +10,537 |
| Frame, article count, training count, `J.full`   | +216,053 | +11,418 | +13,355 |

These counts include all non-End Masses. Keeping a tied End when it was the
earliest winning Mass is common to all six rows. The alphabetic-only training
count gained 107,046 next, so including punctuation and other tokens mattered.
The training count control accounts for much of the gain. Relative to `T.any`,
the `J.full` decision alone added 49,880 next and 8,410 sixes.

Take direct J whenever the width comparison qualifies, otherwise `J.full`.
Against `T.any` this gained 315,142 next, 81,875 sixes and 82,067 through.
Against the same policy limited to P it gained 236,730 next and 68,207 sixes.
When neither direct choice qualified, J still gained 24,904 next and 4,267 sixes
over P. These are additional effects of supplied earlier paragraphs. If the
direct rule declined and `J.full` made no change to One, falling back to
`J-phrase` when it changed +1 lost another 4,592 next and 3,411 through.

The sources also differed at the **same alignment width and number of
witnesses** when both direct choices qualified. E recovered 145,962 of 737,827
next positions against S's 30,412. E recovered 6,025 of 41,651 against U's
3,069. The first control keeps the same inventory of spellings and the second
supplies prose in its original order.

## When the answer must be constructed

Switching from a training opening to an article ending (`T-J`) found 2,969
correct sixes absent from all three sources T, E and P. It lost 560,602 real
sixes overall. Switching from J to T found 1,122 such sixes while losing 36,201
against J alone. At every cut where both changes of origin were possible, their
proposals disagreed as the
[geometry predicts](plan.md#can-two-constructions-corroborate-one-another). Even
when the separate one-position replacement agreed with a change of origin in E,
63,955 of 63,967 agreements used the very same donor position.

Another test was to replace one proposed Mass. In the table, the last column
counts exact author sixes **absent from T, E and P**.

| Decision                                                      | Applications |     Next |      Six | Absent sixes recovered |
| ------------------------------------------------------------- | -----------: | -------: | -------: | ---------------------: |
| Best two-sided J placement                                    |    6,237,995 | −107,292 | −281,106 |                  1,344 |
| Check witnessed variation and repetition afterwards, `J-rest` |       44,267 |     +624 |   +1,265 |                    388 |
| Same check with E only, `E-rest`                              |       40,128 |     +377 |     +996 |                    325 |
| Mark variable positions before looking, `J.mark`              |       49,192 |     +619 |   +1,250 |                    409 |
| Rotate those marks, `J.rotate`                                |       19,717 |     −345 |     −342 |                      2 |
| Mark after resolving ties, `J.elected`                        |       42,786 |     +461 |     +828 |                    296 |

The last row compares to `J.full`, all others to One column. A variable position
requires two alphabetic training alternatives with all other proposal positions
fixed. The first row needs only an alphabetic donor fitting both immediate
neighbors in place of a proposed word absent from J. The other five rows add
position checks and require that the donor recur at least twice in the source.
The right neighbor is a **proposal**, never a revealed answer. Replacing the
article with S or U in the premarked procedure lost 551 and 817 sixes
respectively.

`J-rest` gained 1,937 sixes and lost 672. Its 388 recoveries absent from all
sources occurred in 136 articles. Keeping only the first application with six
real positions per article gave 290 hits against 204, including 77 such
recoveries. An [independent search](../overlap/replies/development.md) of its
issued answers found 15,847 complete sixes absent from T, E and P, of which
15,022 had a six-position reference. The 388 exact matches amount to 2.58% of
those 15,022. On the same selected slots, using both sides beat the left side
alone by 286 sixes but lost 352 next positions. On the
[individual changed Mass](results/dev/mass.tsv), where a reference Mass existed,
both sides got 5,064 of 43,457 correct against 5,529 for left alone.

Of 42,786 marked changes to the tie-resolved proposal, 11,202 followed a change
in that initial proposal. But only 1,169 followed a change **before** the
selected position. Of those, 1,012 had a changed preceding Mass inside the left
alignment. Just 13 differed exclusively before the selected position. In nine of
those cases the original proposal would not have produced the same placement,
and none of the 13 gained a correct six. We found little evidence that an
improvement required a new preceding position in isolation.

With the direct rule taking precedence, adding `J.elected` only on other cuts
gained 119 next, 508 sixes and 461 through, including 291 recovered sixes absent
from every supplied source. These are small increments in a large denominator.

## A clue beyond the disputed word

An [uncommon later article word](follow.md) sometimes distinguished two possible
uses of the same opening. `E-rare` recovered 972 next positions against One's
730 on 10,822 switches to first words absent from J. The matched-frequency check
had only 38 pairs. A [broader test](clues.md) therefore matched the training
counts of both first words and both later words within a factor of two, dropping
the rarity requirement.

Among 525,465 matched openings, a later Mass distinguished one candidate using E
in 77,851 cases. It selected the right **unseen first word** 1,652 times against
1,282 for the other choice. P yielded 1,929 against 1,603 in 81,573 cases. U
yielded 1,093 against 1,066 in 62,434. On 9,375 shared cases where E and U
recommended opposite answers E won 197 to 162.

E won 345 to 280 when both favored words were rarer, 1,140 to 843 when neither
clue occurred in P and 1,008 to 842 when neither appeared in the actual
following six. Requiring identical E membership at every other proposed position
left just 179 against 162. This weakens any claim that the one later word
suffices by itself.

The unrestricted One and `J.full` ballots had 2,029 and 4,708 hits on the very
same 77,851 openings. If `J.full` already chose a member of the matched pair,
switching only to the favored one gained 66 next over 16,209 opportunities and
18 sixes over the 15,287 with six positions left. This test can detect a
connection between contexts while offering little improvement to an unrestricted
writer.

## Repetition and End

With six positions available on both sides, the author repeated the last six 138
times in 29,237,202 cuts. One repeated 141 times, J repeated 5,362 times and
only 36 of J's repeats were right. Among all-alphabetic left sixes J repeated
622 times and was never right. See [events](results/dev/events.tsv) and
[position scores](results/dev/progress.tsv).

In 5,252 cases the J donor stood exactly six positions back in P. Such a donor
necessarily returns the preceding six. It got 1,260 first positions right and
just seven complete sixes. But when an adjacent period was **already** present
before writing, J got 105 of 218 complete sixes right. Many of these came from a
few articles. Do not assume every recurrence is an impending error.

There were 494,077 true paragraph ends. One issued 864,110 immediate stops with
322,637 correct. J issued 834,740 with 316,513 correct. Keeping One's stop
whenever J would remove it gained 4,041 next and 8,429 through, but lost 620
real sixes. The [length table](results/dev/stops.tsv) separates premature stops,
late stops and abstention. All these counts start each trial with the author's
true opening. They cannot measure an uncontrolled run on generated text.
