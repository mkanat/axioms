# What a literal ending can tell us

Take [the paper's column alignment](../../../symbols.md#1-similarity-by-column).
Instead of holding just the last word at zero, require one occurrence of **all**
the visible positions −1, −2, …, −w. Extend w as far as at least three training
pages support. The next position is open. Vote once per occurrence, breaking
ties by training order. End is an ordinary option, and nothing beyond the
opening is visible. This is a [control](plan.md) for the
[return experiment](../README.md), which calls Whole **Suffix**.

On the [Kofçaz development page](https://en.wikipedia.org/?curid=4105292), the
last fifteen visible positions through `Turkey . It is` occur on four training
pages. All four supply `the seat of X district .`. The four Xs differ. The
literal vote takes [Pınarhisar](https://en.wikipedia.org/?curid=4106141), the
earliest one, even though the prompt begins with Kofçaz. The
[separate experiment on returns](returns/README.md) asks what else becomes
available if we notice where each X first appeared. The
[unrestricted experiment](open/README.md) tests that move on all openings. Its
[placement check](open/placement/README.md) also counts correct predictions of
the location of X inside otherwise wrong replies.

## One choice or six

- **Whole** takes the most frequent complete answer, reading up to six tokens or
  through End. A spelling that usually comes next may introduce many different
  endings, so its votes can spread across them.
- **Column** counts one position, writes the most frequent Mass and continues
  only among the rows supplying it. The entire answer is still attested.
- **Refresh** writes the same first Mass as Column, then finds the longest
  supported suffix of this new opening. It can continue from different training
  rows. If even the last Mass lacks three pages, it stops without writing End.

Whenever the retained rows still span three pages, Refresh must keep those same
occurrences. They witness the old suffix plus one word. Matching any earlier
word on three pages would also have allowed that word on the preceding step.
Thus a change first becomes possible when the surviving rows span fewer than
three pages.

## Where a literal ending loses the subject

Take an open continuation suggested by the
[paper's examples](../../../symbols.md#using-sentence-matrixes-to-construct-sentences).
Try `The horse jumped over the`. Change `horse` to `frog`, then to `train`. The
supported suffix in each case is `jumped over the`. Only five training
introductions supply it, even in this large corpus.

- The [railway accident account](https://en.wikipedia.org/?curid=21248651)
  supplies `rails at the curve on 53rd`.
- Two pages, about [a play](https://en.wikipedia.org/?curid=38905217) and
  [a rhyme](https://en.wikipedia.org/?curid=384369), supply `moon` and then
  diverge.
- The other two begin their replies with
  [`edge`](https://en.wikipedia.org/?curid=39631220) and
  [`white`](https://en.wikipedia.org/?curid=43935427).

Whole breaks a five-way tie in favor of the railway account. Column starts with
`moon`, with two votes. Both decisions are the same for all three subjects. Even
[checking for a return of the opening](open/README.md) leaves the railway answer
in place. Here matching the Masses of the final positions gives too little
evidence to distinguish the uses of `jumped`. These are prompts for inspecting
the rule, outside the scored trials.

## On exactly the return experiment's openings

The first column of scores includes End. Two, three and six require that many
real tokens ahead, including punctuation. **Full** requires the exact six or the
whole remaining reply including any earlier End. The six-token score is one
uninterrupted continuation. The writer never gets corrected along the way.

| Split and rule       |    Next |     Two |   Three |     Six |    Full |
| -------------------- | ------: | ------: | ------: | ------: | ------: |
| Development openings | 274,823 | 261,791 | 255,233 | 234,165 | 274,823 |
| Whole                | 122,882 |  69,381 |  48,454 |  22,592 |  43,085 |
| Column               | 136,392 |  77,759 |  52,879 |  21,955 |  40,942 |
| Refresh              | 136,392 |  77,728 |  52,714 |  21,523 |  40,589 |
| Test openings        | 271,011 | 258,165 | 251,807 | 231,001 | 271,011 |
| Whole                | 121,209 |  68,454 |  47,975 |  22,500 |  42,605 |
| Column               | 134,817 |  76,841 |  52,353 |  21,941 |  40,619 |
| Refresh              | 134,817 |  76,793 |  52,190 |  21,610 |  40,347 |

On test, Refresh ran out of support or dropped at least one earlier position on
133,008 prompts. It changed the reply 100,429 times and stopped without End
2,956 times. At six real positions it gained 310 exact replies and lost 641
against Column. There were net gains on 204 test pages and losses on 390.
Development showed the same direction, 275 gains and 707 losses in exact
replies, with 199 pages ahead and 428 behind. Cuts on one page often overlap.

### Does changing the origin ever assemble new wording?

Of 214,107 uninterrupted six-token test replies from Refresh, 27,512 were absent
as a unit throughout **training introductions**. Those included 22,288 distinct
sequences. Only one matched the author's next six. Development had two matches
in 28,223 previously unseen sequences out of 216,632 replies. For those three
exact hits, [another search](../novel.py) found no complete match in any
paragraph of the full training articles. The count measures literal recovery.
Other proposed answers could make sense.

For the one test hit at [Glen Lough](https://en.wikipedia.org/?curid=47548435),
row 38,580 after 18 visible tokens, the prefix ends with `It is located in`. The
longest suffix spans 16 positions on six pages. The complete vote ties six ways
and takes `north county leitrim near the village`. Column gives
`north county donegal near the town`. Refresh gives
`north county donegal near the village`. No future spelling helped choose it.

| Refresh writes | Matched width | Votes for chosen Mass / occurrences |
| -------------- | ------------: | ----------------------------------: |
| north          |            16 |                               4 / 6 |
| county         |            17 |                               4 / 4 |
| donegal        |            18 |                               3 / 4 |
| near           |            19 |                               1 / 3 |
| the            |             1 |                    36,585 / 109,576 |
| village        |             2 |                      2,948 / 36,585 |

The fourth decision is a three-way tie. Only one of the retained occurrences
supports `near`, so the writer returns to all its uses. The earliest witness for
[the last word](https://en.wikipedia.org/?curid=4644) describes another
location. Both exact development hits also depended on ties. One reproduces an
incomplete phrase on the
[Cártama page](https://en.wikipedia.org/?curid=11153065),
`is situated approximately from málaga .`, with no distance between
`approximately` and `from`. Even an exact match can reproduce a defect in the
source. For comparison, see
[reusing a part of the visible opening](returns/README.md).

## Every nonempty opening

Count one cut after every token in every lead, including a cut just before End.
If the last Mass occurs on fewer than three training pages, both rules abstain
and score a miss. The [overlap screen](../ledger.py) removes entire leads that
occur in a training paragraph or share a contiguous run of 32 or more tokens
with one, anywhere in the full training articles.

| Sample and rule      |      Next |       Two |     Three |       Six |      Full |
| -------------------- | --------: | --------: | --------: | --------: | --------: |
| Development openings | 3,180,410 | 3,052,859 | 2,989,107 | 2,798,816 | 3,180,410 |
| Whole                | 1,058,540 |   504,707 |   335,398 |   168,920 |   313,405 |
| Column               | 1,231,358 |   589,453 |   370,868 |   163,851 |   291,380 |
| Screened development | 3,014,881 | 2,891,988 | 2,830,547 | 2,647,164 | 3,014,881 |
| Whole                |   961,636 |   429,561 |   269,791 |   118,382 |   254,700 |
| Column               | 1,128,886 |   511,014 |   303,445 |   114,216 |   233,949 |
| Test openings        | 3,154,827 | 3,027,590 | 2,963,994 | 2,774,261 | 3,154,827 |
| Whole                | 1,050,895 |   501,735 |   333,227 |   166,978 |   311,751 |
| Column               | 1,222,759 |   586,467 |   368,672 |   162,209 |   289,953 |
| Screened test        | 2,993,214 | 2,870,603 | 2,809,301 | 2,626,432 | 2,993,214 |
| Whole                |   956,162 |   428,478 |   269,369 |   117,842 |   254,518 |
| Column               | 1,122,391 |   509,682 |   302,685 |   113,663 |   233,680 |

Test support covered 3,115,181 openings. Of those, 327,228 matched only the last
Mass and 656,718 matched two. Whole had 4,769 more exact sixes, but Column had
171,864 more next positions right. Whole also favors stopping. It proposed
immediate End 121,763 times, correctly 57,109 times. Column did so 105,265
times, correctly 52,679 times. There were 63,625 actual ends.

## Reproduce

Use the [parent setup](../README.md) through constructing the opening requests.
Every command runs from the repository root. The writer uses the lead index, a
C++20 compiler and about 5 GiB of memory. The prompt mode needs only the
training index.

```sh
python3 -m ai.training.recurrence.suffix.write --prompt 'The frog jumped over the'
python3 -m unittest ai.training.recurrence.suffix.test_suffix
sha256sum -c ai/training/recurrence/suffix/before.sha256
for split in dev test
do
    python3 -m ai.training.recurrence.suffix.write "$split"
    python3 -m ai.training.recurrence.suffix.score "$split"
    python3 -m ai.training.recurrence.suffix.write "$split" --all
    python3 -m ai.training.recurrence.suffix.every "$split" > "tmp/symbols/recurrence/suffix/$split.all.score"
    python3 -m ai.training.recurrence.suffix.audit "$split"
    python3 -m ai.training.recurrence.suffix.audit_every "$split"
done
sha256sum -c ai/training/recurrence/suffix/results.sha256
```

[The scanner](write.cpp) narrows the shared training index at each earlier
position. It reorders entries in its own memory, only within groups already tied
on every later position. Results under `tmp/symbols/recurrence/suffix/` use
zero-based rows, numbers of visible tokens and space-delimited training IDs.
Zero is End. A short answer without zero is an abstention. The `.evidence` files
report votes, numbers of top candidates including the winner, and earliest
positions in the shared training text. Column positions refer to the final
visible Mass of the original alignment. Refresh positions refer to the most
recent alignment.

[The separate replay](audit.py) finds a short run inside each claimed suffix and
checks every complete occurrence, any possible extension and the original votes.
On the return experiment's openings, including searches after generated words,
it agreed on 630,716 distinct development suffixes and 624,111 test suffixes.
These checks made 342,742,824 and 339,058,469 visits to training occurrences,
allowing one training site to contribute to several suffixes.

[The unrestricted replay](audit_every.py) also checked every abstention. It
agreed on all 2,177,347 distinct development suffixes and 2,160,545 test
suffixes after 638,873,023 and 638,450,760 occurrence visits. The
[two scoring paths](every.py) compare all common answers and support counts
directly. These checks share the training index.
