# Let spelling changes check the movements

Two [earlier results](insertions.md) pulled in opposite directions. Setting
aside `still` exposed the spelling to change, and a wider search helped turn
statements into questions. But setting aside `like` often spoiled a perfectly
good statement. Could the older spelling evidence tell us when to leave a word
in place?

These are the exact words the program gives on new inputs, with normal
capitalization and spacing for display.

| Input                                | Earlier 32 insertions                   | Also check spelling and movement       |
| ------------------------------------ | --------------------------------------- | -------------------------------------- |
| Does she like this little telescope? | She like does this little telescope.    | She likes this little telescope.       |
| He usually repairs the blue clock.   | Do he usually repairs the blue clock?   | Does he usually repair the blue clock? |
| I almost bought the green telescope. | Do I almost bought the green telescope? | Did I almost buy the green telescope?  |
| She never fixed the bronze gate.     | Do she never fixed the bronze gate?     | Did she never fix the bronze gate?     |
| She always tries the blue door.      | Do she always tries the blue door?      | Do she always tries the blue door?     |

The last row exposes a limit. Removing `always` still leaves a spelling the
program cannot change correctly.

## Two observations about the same Mass

We returned to the [paper's question](../../symbols.md#alignment-by-mobility) of
using what we have learned about Mobility to find further alignments. The first
study of insertions required three different initial movers H. Here we allowed
even a single witness of `H A Z B ?` alongside `H A B ?`. This gave 278 possible
Z, excluding the separate expansion `not`.

For each Z, count those witnesses Q. Also count S, the statement contrasts
`A Z B .` alongside `A B .`. A is a learned opening, B a nonempty tail. Count
the earlier movements of Z and all training contrasts supporting retained
spelling changes **from or to** Z, including the realignment on other
statements. No reader judgments enter these counts.

| Mass Z  | Different H |   Q |     S | Movements | Spelling | Permit |
| ------- | ----------: | --: | ----: | --------: | -------: | ------ |
| really  |          11 | 645 | 1,189 |         0 |       29 | Yes    |
| still   |           7 | 627 |   848 |         0 |       14 | Yes    |
| like    |           3 |   3 |     0 |         0 |      373 | No     |
| usually |           2 |   7 |   124 |         0 |        0 | Yes    |
| almost  |           2 |   7 |   300 |         0 |        0 | Yes    |
| got     |           2 |   4 |    14 |         0 |      139 | No     |
| is      |           1 |   1 |    15 |       909 |        0 | No     |
| never   |           1 |   1 |   773 |         0 |        0 | Yes    |
| ever    |           8 | 160 |     0 |         0 |        0 | Yes    |

The [plan](support-plan.md) set two checks. First require three H or at least
three statement witnesses. This leaves 98. Then require Q to exceed the combined
evidence of movement and spelling. This removes eight. Compared with the earlier
32, the final 90 add 59 and remove `like`. Use the same operation of temporarily
removing a run, applying the previous procedure to what remains and restoring
the run. See the [counts](evidence.tsv) and [implementation](support.py).

We corrected an omission after freezing predictions. The shorter statement had
to allow a single remaining word after A. Two counts for `finally` and one for
`never` were missing. All 24,640 predictions and all reading sheets remained
identical on regeneration.

## A new sample

Take remaining Tatoeba development groups. We used every qualifying question
with an insertion candidate after A, restricted to the three addition and
spelling heads. Add 60 of 1,541 others with room at that site. Statements are
more numerous, so we took 280 each from four groups. Classify by the first site
among all 278 candidates, before applying checks. The brackets below separate
cases with only one H by the decision of the combined rule.

| Input     | Different H    | Available | Sample | Agreed | Earlier 32 | Both checks | Gains, losses |
| --------- | -------------- | --------: | -----: | -----: | ---------: | ----------: | ------------: |
| Statement | At least three |     2,055 |    280 |    275 |        227 |         227 |          0, 0 |
| Statement | Two            |     2,340 |    280 |    279 |        250 |         268 |         20, 2 |
| Statement | One (admitted) |       978 |    280 |    280 |         36 |         230 |        196, 2 |
| Statement | One (rejected) |    10,011 |    280 |    280 |        259 |         259 |          0, 0 |
| Question  | At least three |       400 |    400 |    384 |        337 |         362 |         25, 0 |
| Question  | Two            |       240 |    240 |    219 |        214 |         218 |          4, 0 |
| Question  | One (admitted) |        13 |     13 |     13 |          7 |          10 |          4, 1 |
| Question  | One (rejected) |       407 |    407 |    402 |        399 |         399 |          0, 0 |
| Question  | Other          |     1,541 |     60 |     58 |         56 |          56 |          0, 0 |

Two independent AI writers received each request. Both declined two statements
and 25 questions. All rules tried every input, including those. The
[score file](support-scores.tsv) also compares with each writer separately. With
both checks, the program matched writer A on 984/1,118 questions it wrote and
1,050/1,093 statements. For writer B these were 988/1,118 and 1,052/1,089.
Shared-model answers can carry shared biases.

The statement sample intentionally overrepresents the promising one-H
candidates. Multiply each stratum's exact and agreed counts by available divided
by sampled. Divide the sum of the weighted exact counts by the sum of the
weighted agreed counts. This descriptive estimate for the 15,384 available
statements is **91.1%** with both checks and **85.7%** with the earlier 32. The
unweighted sample gives 88.3% and 69.3%. Neither figure estimates performance on
unrestricted statements.

## Which decision mattered?

| Words allowed to be set aside      |  Words | Ask / 1,114 | Tell / 1,076 |
| ---------------------------------- | -----: | ----------: | -----------: |
| None                               |      0 |         659 |          974 |
| Earlier repeated evidence          |     11 |         702 |        1,019 |
| Earlier broad evidence             |     32 |         772 |        1,013 |
| Check competing evidence on the 32 |     31 |         772 |        1,038 |
| Any witnessed insertion            |    278 |         639 |          807 |
| Only the first check               |     98 |         656 |          945 |
| Only the competing evidence check  |    261 |         983 |        1,031 |
| Both, but ignore movement          |     91 |         816 |        1,045 |
| Both, but ignore spelling          |     96 |         818 |        1,004 |
| Exclude on any competing evidence  |     88 |         960 |        1,045 |
| **Both checks**                    | **90** |     **984** |    **1,045** |

A few words explain much of the change. Inspect the
[per-word scores](support-words.tsv).

- Protecting `like` alone reversed 25 failures in 96 agreed questions. This
  accounts for most of the 32 net improvements when returning a statement. On
  previously excluded words with one or two H there were eight gains and one
  loss among 634 agreements.
- In the other direction `never` went from 24 to 140 exact questions out of 174.
  The other words together account for another 96 net gains. New uses include
  the words in `this book` and `that book`. For `book`, 12/14 worked compared
  with 0/14 earlier. An insertion can be part of the Collection that the mover
  crosses.
- Ignoring movement adds just **one** Mass, `is`. Ignoring spelling adds `feel`,
  `found`, `got`, `had`, `like` and `look`. A different inventory might give
  very different outcomes.
- Omitting the first check changes one proposed question and 22 statements. The
  extra support condition gave little new information when asking.
- These results cannot establish a precise ratio. Where competing evidence
  occurs, the nearest ratios on opposite sides are 3/14 and 645/29. The same 90
  Masses also emerge by taking the 88 with support and no competing evidence
  plus the earlier eleven, which overlap on nine.

## Checks on the source

The 2,240 samples had separate groups and no exact normalized training inputs.
The combined procedure actually removed words on 871 rows. Fourteen more
qualifying rows were too short. After removal, 184 of those inputs matched a
training row, compared with 130 for the earlier 32. Exclude any original or
shortened form **under any control** occurring within a training row or within
one word edit of one. Scores on the remaining agreements were 279 to 339 of 387
when asking and 314 to 320 of 334 when returning. Of the exact results overall,
979 and 849 were absent as stretches of training words.

On CK inputs the change was 344 to 428 of 483 when asking and 532 to 554 of 577
when returning. For other contributors it was 428 to 556 of 631 and 481 to 491
of 499.

The counts show when setting a word aside can help **construction**.
[The reading test](omission.md) asks when it must actually come back.
