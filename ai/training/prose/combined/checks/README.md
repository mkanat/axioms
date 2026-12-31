# What did the combined writer have to assemble?

On development the [combined writer](../plan.md) correctly completed
**2,035,155** six-position openings. Almost all of those sixes had already
appeared in training. A further **53,086** occurred in the visible article
alone. Just **7,735** occurred in neither place.

Those 7,735 recoveries are the reason for this investigation. In
[Similarity from Symbols](../../../../symbols.md#position-vs-mobility), a Mass
is the perceptible form, Position records where it occurred, and repeated
placements give evidence about its Mobility. A genuinely new sequence of Masses
tests whether the observations support a placement beyond an exact copy. The
same words can still refer to different things. A new sequence can preserve a
familiar formula.

A [worked example](walkthrough.md) shows how one two-word Collection can change
both adjacency and the position of a later word.

## An independent read of every decision

Use the [2026 English Wikipedia prose](../../../corpus/links/README.md) with
3,391,170,214 training tokens. At each [opening](../../files.md) the writer sees
this paragraph through a particular token and the completed earlier paragraphs
of the same article. It can consult training. It cannot see whether the next
position is a word, punctuation or End. Every question starts again from the
supplied text. Development has 34,488,176 openings from 71,603 nonempty
articles.

The [audit plan](plan.md) takes the component answers as given. A separate
implementation reconstructed both ballots without looking at the combined
replies, then compared **every** position of every answer. The sparse ledgers
agreed byte for byte. An [additional check](consistency.py) compared which
writer won even when the same answer was proposed by several. All
[68,976,352 source decisions and 346 counts](results/dev/consistency.log)
agreed. The next-position ledger has 10,360,619 changes from One in the full
recorded answers. Only 9,272,671 change the next Mass itself.

The rules and the strongest literal comparisons were selected on development.
Treat these measurements as exploratory. The [small rehearsal](results/pilot/)
served to check the measurements and suggest controls. Its first 500 development
articles also belong to the full development set.

### Paired development counts

| Question                    |   Openings | Strong literal correct | Combined correct |  Gained |    Lost | Net outside ten best articles |
| --------------------------- | ---------: | ---------------------: | ---------------: | ------: | ------: | ----------------------------: |
| Next, including End         | 34,488,176 |             11,477,984 |       11,792,324 | 694,603 | 380,263 |                      +303,767 |
| Six real positions          | 31,573,483 |              1,908,914 |        2,035,155 | 170,057 |  43,816 |                      +118,769 |
| Fewer than six, through End |  2,914,693 |                842,224 |          832,182 |  31,504 |  41,546 |                       −11,248 |
| Six or earlier End          | 34,488,176 |              2,751,138 |        2,867,337 | 201,561 |  85,362 |                      +108,427 |

Next-position agreement rose from 33.28% to 34.19%. Exact sixes rose from 6.05%
to 6.45%. The shorter endings show a cost. The writer gained on the whole
six-position question while **losing 10,042** on those short endings. A
preference for an immediate End can improve one score at the expense of another.

- Against the direct article ballot with One as fallback, the combined writer
  gained 113,360 exact sixes and lost 42,224. Relative to the strong literal
  comparison, 19,023 articles gained more sixes than they lost and 6,391 did the
  opposite.
- On paragraphs without a complete match or shared run of 32 positions in
  training, the combined writer recovered 746,355 of 29,320,240 sixes. The
  strong literal writer recovered 632,965. This removes one source of copying
  while leaving many shorter familiar sequences.
- At 452,100 six-position disagreements among eligible interventions, after
  separating End vetoes, the chosen intervention matched 15,706 authors'
  continuations. The first lower-priority different proposal matched 8,311. The
  immediate End veto separately gave up 3,020 exact sixes while gaining 31,998
  replies on the score including earlier End. These counts select conflicts at
  the same openings.

[Scores](results/dev/scores.tsv) · [Answer lengths](results/dev/offers.tsv) ·
[Conflicts](results/dev/conflicts.tsv)

## Where the correct sixes had already appeared

A piece must occur intact in one paragraph. The visible article includes
completed earlier paragraphs and this paragraph only through the original
opening. An occurrence spilling into even the first withheld position does not
qualify.

| Actual six appeared in            |  Questions | Strong literal correct | Combined correct |     Net |
| --------------------------------- | ---------: | ---------------------: | ---------------: | ------: |
| Training alone                    |  7,393,368 |              1,851,297 |        1,885,279 | +33,982 |
| Both training and visible article |    207,791 |                 57,617 |           89,055 | +31,438 |
| Visible article alone             |    121,638 |                      0 |           53,086 | +53,086 |
| Neither                           | 23,850,686 |                      0 |            7,735 |  +7,735 |

Of 60,821 correct sixes absent from training, **47,419** had appeared in a
completed earlier paragraph alone, **4,470** in the open paragraph alone and
**1,197** in both. Those repeats account for most of the apparent novelty when
only training is checked. Another distinction is placement. Of the sixes
available somewhere but never immediately following the same last visible Mass,
the combined writer recovered 1,449 of 2,440,808.

The term **fresh** below means absent as a continuous sequence from all three
sources. A fresh proposal may be wrong. The author may have written something
fresh while the writer supplied a copy. The two denominators are therefore
different.

| Unit                        | Fresh author opportunities | Fresh writer proposals | Exact matches | Share of opportunities | Share of proposals |
| --------------------------- | -------------------------: | ---------------------: | ------------: | ---------------------: | -----------------: |
| Last supplied and next Mass |                  1,088,136 |                 46,821 |        10,566 |                  0.97% |             22.57% |
| Six new positions           |                 23,850,686 |                 89,443 |         7,735 |                 0.032% |              8.65% |

Proposals include 116 pairs and 4,919 sixes with too little text remaining. The
writer had to decide before learning that fact. We checked the successful cases
twice, once from the author's later alignment widths and again by searching the
original article and training positions for the issued words. Every real change
from One proposed by the stronger literal or direct article comparison had a
complete witness in its own source.

[Author exposures](results/dev/exposure.tsv) ·
[Proposal counts](results/dev/coverage.tsv)

## New adjacent Masses

Let X be the last supplied Mass and Y the proposed next one. Writing a fresh
ordered pair X Y often involved following a spelling never seen in training.
Supplying the training-absent spelling itself was much less common.

| Training lacked | Actual fresh pairs | Exact matches | Exact where both alphabetic |
| --------------- | -----------------: | ------------: | --------------------------: |
| Neither Mass    |            936,686 |         1,408 |                         806 |
| X alone         |             77,253 |         8,991 |                       1,128 |
| Y alone         |             72,252 |           167 |                          93 |
| Both Masses     |              1,945 |             0 |                           0 |

In 8,968 of the 8,991 successes following an unknown X, this was its first
appearance in the article. Every one of the 167 successes supplying a Y missing
from training already had Y available in the article. No writer produced an
entirely unavailable spelling.

## How much was assembled?

The 7,735 exact fresh sixes occurred across 2,276 articles. Of these successes
5,756 were in the paragraphs clear of long copies, 2,398 were entirely
alphabetic and 269 included at least one spelling absent from training. The
groups overlap.

| Source of a fresh six | Proposed | Correct |
| --------------------- | -------: | ------: |
| Confirmed return      |   72,283 |   6,842 |
| Opening Collection    |   11,414 |     674 |
| Article slot          |    5,746 |     219 |

Of the exact fresh sixes, 3,373 had a previously observed contiguous piece of
length five somewhere in the supplied text or training, 2,984 had four as the
longest such piece, 1,368 had three and ten had two. In 5,879 cases **every
internal adjacent pair** was familiar. There was one new internal link in 1,473
cases and two in 383. In 207 cases the transition from the supplied opening into
the answer was itself new.

At least two available pieces were needed to cover 6,246 hits and three to cover
the remaining 1,489. No hit needed more. The writer could replace one earlier
Collection in a training passage, leaving a part on each side. That construction
already limits its answers to at most three observed pieces and two new joins.
It can never recover a six requiring four pieces or containing a completely
unavailable Mass. [A stronger check](bound.md) asks when the needed pieces can
share the actual geometry of an exchange.

## Reproduction

See the [reproduction instructions](reproduce.md),
[table definitions](tables.md), the [one-exchange test](flanks.md), the
[reopening comparison](chains.md) and the later
[additional checks](additional.md). Only counts and code are distributed here.
The corpus, ledgers and original positions remain in the local experiment
directory.
