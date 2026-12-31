# How much of the passage was already there?

A writer can generate a new six-token answer by changing just one name in a
familiar passage. It can also use a pattern shared by passages whose interiors
differ considerably. We found both in the [opening experiment](../README.md). Of
**2,341** correct six-token answers where Prefer used Move and the repeated
phrase fit in full, **1,150** fit a training passage allowing the opening
Collection to vary in both places. On **1,191**, the rest of the passage had
changed too.

Following the
[paper's alignment of Collections](../../../symbols.md#alignment-of-collections),
we then used the extent of agreement at **both ends** of the interior to choose
which observations to use. This improved the choice of **literal** continuations
too.

## A familiar passage with one change

After eight tokens of this
[test introduction](https://en.wikipedia.org/?curid=4288593) the writer had
everything to the left of the bar. Its six-token continuation, on the right,
agreed exactly with the author.

```text
Rębiechowo railway station is a railway station serving | the town of Rębiechowo , in
Reda       railway station is a railway station serving | the town of Reda       , in
```

The six tokens to the right of the first bar never occurred together in 3.56
billion training tokens.
[The second line](https://en.wikipedia.org/?curid=4239790) is a complete
training match after changing the two occurrences of the same Mass. Of 511
aligned training sites, 15 supplied the most common literal answer,
`the city of Gdańsk , in`. Forty-seven different opening names supported the
winning `the town of X , in` proposal.

The examples here use the
[November 2023 English Wikipedia snapshot](../../corpus/README.md) by Wikipedia
contributors. We count positions from zero, include punctuation, compare
case-folded spellings, and sometimes restore capitalization for display. Article
links identify pages that may have changed since the snapshot.

## Search for the whole passage

Write a prompt as `X P`. X is the opening Collection selected by the writer, and
P contains **every visible token after X**. The proposed continuation is
`D X E`. D and E can each be empty. Use the position where the writer proposed
the return, even if X occurs at other positions too.

In Move, each training observation with a return votes for **positions within
X** in place of the returning words. These positions take the width of the new
X. The writer inserts its actual spellings after the vote. A site without a
return votes for its original words. The late substitution control instead
counts only literal words, then makes the exchange if the first site for the
winning answer had a return.

Search **anywhere inside any one training paragraph** for `Y P D Y E`. Allow Y
to be any nonempty Collection, including X, of any length. Require the same
spellings in both copies of Y and preserve P, D and E literally. If a proposed X
would continue past the sixth token, score the visible answer but keep requiring
a complete Y in training.

The following counts use test cuts with at least six real tokens remaining. The
[Prefer rule](../plan.md) uses Move when the chosen proposal includes part or
all of X and has at least two votes. An early End is a miss.

| How much of the second X fits? | Complete training passage | No such passage |            All |
| ------------------------------ | ------------------------: | --------------: | -------------: |
| X fits, exact answers / cuts   |             1,150 / 4,626 |  1,191 / 10,658 | 2,341 / 15,284 |
| X cut short                    |                  72 / 423 |     140 / 1,755 |    212 / 2,178 |
| Both                           |             1,222 / 5,049 |  1,331 / 12,413 | 2,553 / 17,462 |

Of the 1,222 exact answers in the first column, 1,217 admit a different Y and 21
admit the original X. Some have both. A vote from the writer's own observations
supplies a complete match in 1,219. Restricting the search to the very start of
a training introduction with a Y of **the same width** as X still gives 1,127.

On the 10,658 cuts with a complete X proposed and no such passage,
[paired counts](test-returns.txt) separate shared successes from cases where
another rule recovered the answer.

| Alternative on these same cuts                     | Both right | Only Move | Only alternative | Both wrong |
| -------------------------------------------------- | ---------: | --------: | ---------------: | ---------: |
| Literal vote on the same sites                     |         47 |     1,144 |              129 |      9,338 |
| Insert X in the first source of the literal winner |        693 |       498 |              145 |      9,322 |
| [Longest supported suffix](../suffix/README.md)    |         82 |     1,109 |              211 |      9,256 |

Move helped choose this sample. Its own proposed answer had to pass the passage
screen. A different reply on a failure could be familiar. Of the 1,191 Move
successes, 1,148 lacked even a training occurrence of `P D`.

We also ran the screen on **every** original proposal returning X, including
ones with just one vote. Move chooses an entire answer. Step chooses one
position at a time and keeps just the observations agreeing so far. The rules
chose different sets of openings.

| Original writer | All return proposals | With whole passage | Complete X without whole passage |
| --------------- | -------------------: | -----------------: | -------------------------------: |
| Move            |       2,585 / 21,231 |      1,234 / 5,563 |                   1,210 / 13,594 |
| Step            |       2,526 / 22,283 |      1,224 / 5,904 |                   1,173 / 14,329 |

## How much of P changed?

Every aligned training observation has its own P′. Keep as many positions as
possible that match exactly at the two ends of P and P′ without overlapping.
Call their combined length L. The width of the smallest single interval we must
allow to change is `g = max(length(P), length(P′)) − L`. It is one between
`is a large town in France .` and `is a town in France .`, and zero for
identical P and P′ regardless of the widths of X and Y.

In [Dynamic priority scheduling](https://en.wikipedia.org/?curid=8355429), a
development introduction, the positions immediately after X read `is a` and the
prompt ends `. The goal`. Thirty-one different openings supported `of X is to`.
The author wrote `of dynamic priority scheduling is to`. Every supporting site
required a change at least 16 positions wide. A closer site about a
[robot hand](https://en.wikipedia.org/?curid=30252134) needed only 15. It
suggested `of this research project is to` and lost.

A [stricter screen](plan.md) on the original Prefer calls required all of the
following.

- X fits with at least one further token in a six-token proposal.
- The proposal occurs neither in training nor in the prompt.
- No complete `Y P D Y E` occurs and every supporting observation has `g ≥ 4`.
- The complete introduction shares neither an entire paragraph nor a run of 32
  tokens with a training paragraph. This last check uses the reference for
  analysis only.

This leaves **353 exact answers in 4,842 cuts** on test. Inserting X only after
the literal vote gives 254, with 206 shared hits. Suffix gives 63, all on other
cuts. Taking only the first qualifying cut per page leaves 124 against 45 for
Suffix on 3,018 pages. Development gave 289 of 4,813 across all qualifying cuts.

Two examples show how similar evidence can help or hurt. Twelve different
openings, including
[King Philip Regional](https://en.wikipedia.org/?curid=5546307), supported
`of the X School` for
[North Kansas City](https://en.wikipedia.org/?curid=4220654). The author used
the same phrase. For [Highlands Ranch](https://en.wikipedia.org/?curid=6790280),
seven other schools supported `of X Community Unit School`. The author and
Suffix agreed on `of the Douglas County School District`. A phrase can move into
the right kind of position while naming the wrong organization.

## What was new about X?

The screen above asks about the proposal. The opening X could itself be well
known. We [checked its individual Masses](test-masses.txt) after seeing how few
successes involved an unfamiliar opening.

| Training evidence for X       | All complete returns selected by Prefer | Stricter screen |
| ----------------------------- | --------------------------------------: | --------------: |
| X had occurred                |                          2,276 / 13,994 |     347 / 4,366 |
| All spellings known, X absent |                              15 / 1,074 |         3 / 415 |
| At least one spelling absent  |                                50 / 216 |          3 / 61 |

The six successes in the last two rows of the strict column are on **four
pages**. Two are adjacent cuts in the [Institut example](../README.md). One
repeats [NGC 4733 is](https://en.wikipedia.org/?curid=55103932), including `is`.
The previously unwitnessed spellings are
[Sukarouli](https://en.wikipedia.org/?curid=50581900), twice on adjacent cuts,
and [Toiberry](https://en.wikipedia.org/?curid=66568251), once. Sukarouli had
already recurred earlier in its prompt. On those same 476 openings late
substitution got six answers right and Suffix got eight. This small subset gives
little evidence that voting before substitution helps with a wholly unseen X.

We also [grouped adjacent cuts](test-returns.txt) after seeing the test results.
Keep the first qualifying attempt per proposed return position, page and X
width. The strict subset then has 155 hits in 3,660 attempts, against 53 for
Suffix. Align two positions just after X and three just before its proposed
return. There are 129 such frames among those 155 hits. The ten most successful
account for 33. Closely related formulas can still have different frames.

## Choose observations by how far the alignment extends

Start again with **every** training site meeting the original two extended
origins, including sites without a return. The following rules depend on the
visible opening alone. Each keeps all sites tied by its criterion and runs the
same whole-continuation vote.

- **Nearest** keeps the smallest interval width g.
- **Ends** keeps the largest L. The length of the unmatched interior is free.
- **Length** keeps the smallest absolute length difference, ignoring any
  agreement beyond the two required origins.
- **Exact first** uses just the sites with an identical P when any qualify.
  Otherwise use Ends.

The three-page, three-opening support requirement applies to the original pair
of origins. The sites left after this further selection can be few. On 67,750 of
the 271,011 eligible test openings Exact first kept just one site. On 190,752 it
kept no site with a return. The whole moving vote was tied on 98,407 openings.
The first contributing site breaks the tie.

The [initial plan](plan.md) covers the first three. On development, Nearest did
better than Ends when P matched in full. Ends did better elsewhere. We
[recorded Exact first](comparison.md) after seeing some other test results and
before reading the test output of either of those comparisons.

| Exact six-token answers                     | Development |    Test |
| ------------------------------------------- | ----------: | ------: |
| Eligible openings with six tokens remaining |     234,165 | 231,001 |
| Suffix                                      |      22,592 |  22,500 |
| Prefer                                      |      24,666 |  24,577 |
| Original Move on every eligible opening     |      15,569 |  15,613 |
| Length                                      |      18,034 |  17,889 |
| First site tied for Nearest, transferring X |      21,966 |  21,925 |
| Nearest, counting literally                 |      25,055 |  25,097 |
| Nearest                                     |      27,318 |  27,292 |
| Ends                                        |      27,339 |  27,235 |
| Nearest return with two votes, else Suffix  |      24,223 |  24,134 |
| Original Prefer calls to Move, else Nearest |      27,135 |  27,189 |
| Exact first                                 |      27,739 |  27,589 |

On test, Nearest won 15,399 to 15,045 over Ends on 67,399 cuts with an exact P
among the aligned sites. They obtained 11,893 and 12,190 respectively on the
remaining 163,602. The combination improved on both rules in both splits. Its
margin over Nearest on the first eligible six-token opportunity per page was
just **3,306 to 3,304**. Suffix got 2,990 of these 35,011.

Across **all** 2,774,261 test openings with six real positions left, preserving
Suffix wherever no frame qualified gave Exact first **172,067** against 166,978.
Excluding duplicated introductions and 32-token overlaps left 121,866 against
117,842 in 2,626,432 cuts.

## What happened inside the vote?

We [reconstructed the same decisions](exact.md) after seeing the results.
Keeping exactly the same training observations lets us vary only the use of X.
The column choices keep just the witnesses that agree with the next token, then
decide the following position. Each row uses the same rule throughout the reply.
The first position includes End. The other columns require that many actual
tokens in the reference.

| Test, Exact first sites       |     One |     Two |   Three |     Six |
| ----------------------------- | ------: | ------: | ------: | ------: |
| Opportunities                 | 271,011 | 258,165 | 251,807 | 231,001 |
| Whole, literal                | 128,272 |  76,255 |  53,978 |  25,375 |
| Whole, insert X after voting  | 129,417 |  77,928 |  55,785 |  26,937 |
| Whole, move X before voting   | 129,950 |  78,701 |  56,583 |  27,589 |
| Column, literal               | 135,644 |  80,887 |  56,748 |  24,846 |
| Column, insert X after voting | 136,711 |  82,529 |  58,592 |  26,602 |
| Column, move X before voting  | 137,064 |  83,128 |  59,192 |  27,084 |

Moving X in the whole vote gained **2,360** exact sixes and lost **146**
compared with the literal vote. More pages gained than lost, 791 to 62. Against
inserting X only after the vote, the gain was 780 and the loss 128. Choosing by
column gave more correct short continuations. The whole vote recovered 505
additional exact sixes in total.

A different question is where the **3,012** additional hits over Prefer came
from. We [split these cuts by both decisions](test-changes.txt). On 207,134 cuts
Prefer used Suffix and Exact first also wrote a literal answer. This accounts
for **2,806** of the gain. Switching from an original return to a literal answer
added 155, and from Suffix to a return added 75. Where both moved X, Exact first
lost 24 overall. A better choice of observations helps even in writing that does
not call for X.

We also [repeated the whole-passage check](test-reuse.txt) on the new
observations. The columns below include only proposals returning X in full, even
when supported by just one site. Each writer chooses its own sample.

| Exact first on test | Exact answers / cuts | With whole passage | Without whole passage |
| ------------------- | -------------------: | -----------------: | --------------------: |
| Move                |       2,291 / 14,840 |      1,178 / 5,589 |         1,113 / 9,251 |
| Step                |       2,272 / 15,518 |      1,164 / 6,046 |         1,108 / 9,472 |

On the **9,251** Move proposals without a whole passage, the paired literal vote
got 126 right. Inserting X after voting got 908. Prefer got 1,059 and Suffix
got 179. The 1,113 hits from moving X before voting were spread over 413 pages.
The table omits 202 hits among 1,813 truncated proposals for Move and 200 among
1,816 for Step.

## When even P is new

Search all training paragraphs for **P alone**. The following selection uses the
visible prompt before checking either proposal. In both groups Exact first and
Ends must agree. The final three columns use the same sites.

| Test                |    Cuts | Suffix | Prefer | Literal | Insert after voting | Move before voting |
| ------------------- | ------: | -----: | -----: | ------: | ------------------: | -----------------: |
| P absent            | 162,111 |  8,878 |  9,878 |  11,004 |              11,854 |             12,076 |
| P and X each absent |  20,575 |    947 |    969 |   1,207 |               1,240 |              1,246 |

The first row gives a 1,072-answer gain from moving X in the vote over the same
literal sites. On the second row moving X before voting added only six hits
across two pages over inserting it afterwards. Most of the improvement over
Suffix there was already present in the literal responses.

For an illustration of what can happen when P is new, take the opening
[Sheesh Ram](https://en.wikipedia.org/?curid=70981842) at cut 148. Prefer
suggested `him with the Padma Shri award`. Of 23 observations matching `( born`
and `of India honoured`, four matched 12 positions, including
`. in the year 2022 , Govt of India honoured`.

| Training opening                                                    | First words after the cut                   |
| ------------------------------------------------------------------- | ------------------------------------------- |
| [Darshanam Mogilaiah](https://en.wikipedia.org/?curid=70356664)     | him with the Padma Shri award               |
| [R Muthukannammal](https://en.wikipedia.org/?curid=70410622)        | Muthukannammal by conferring the Padma Shri |
| [Abdul Khader Nadakattin](https://en.wikipedia.org/?curid=70426793) | Abdul Khader Nadakattin by conferring the … |
| [V L Nghaka](https://en.wikipedia.org/?curid=70478431)              | V L Nghaka by conferring the …              |

The literal vote on these four sites gives a four-way tie and takes the first.
In the second row just part of the opening returned. The final two rows both
repeat the entire opening name immediately. They jointly supply **Sheesh Ram by
conferring the Padma**, an exact six-token match absent from training. We picked
this case after inspecting the results.

Among the 118,964 eligible cuts where the author's six tokens were absent, Exact
first recovered 1,834. Prefer recovered 1,871. Retaining the original Prefer
calls to Move and otherwise using Nearest recovered 1,998. This last group
depends on the hidden answer. Better overall results can coexist with fewer hits
on new wording.

## What these checks establish

Masses at both ends of different Collections give evidence about positions that
another Collection can occupy. An exchange can then supply more words past the
point where its length changed. These results concern **observed Mobility and
exact agreement**. They do not establish the Meaning of a name or the truth of a
statement. The incorrect school districts illustrate the limit. The units are
introductions, often spanning periods, with highly repeated formulas. Adjacent
cuts and related pages are dependent. Other studies have used this split too.

We [checked 152,464 test witness records against the text](audit.py) and
independently replayed the decisions on 1,017 test cuts with 7,283,149 eligible
training sites. A [second search](absence.py) read all 3,559,279,376 training
tokens in order without the position lists. It recovered the same first
positions or absences for every P and P D in both splits and confirmed each
reported absence of a whole passage.

See the [reproduction instructions](reproduce.md), [development](dev.txt) and
[test](test.txt) reports and the matched [development](dev-contrast.txt) and
[test](test-contrast.txt) controls. After producing the ledgers, inspect
specific decisions and witnesses with

```sh
python3 -m ai.training.recurrence.structure.trace test 349 8
python3 -m ai.training.recurrence.structure.trace dev 4892 24
python3 -m ai.training.recurrence.structure.trace test 54277 148
```
