# A second return from the middle of an opening

The [first study](../README.md) chose between whole replies. Most of its errors
could never be fixed by choosing a different one. Here we **change the words
inside the chosen reply** by applying a similar alignment again.

Consider [James R. Peterson](https://en.wikipedia.org/?curid=17570862). The
visible paragraph begins with a reference to the South Dakota Senate. The
closest training witness is about
[David E. Boswell](https://en.wikipedia.org/?curid=17808204) and the Kentucky
Senate. The witness repeats its state in the next passage. The earlier writer
copies that name. The new rule uses the positions of the earlier state names to
move `South Dakota` into the place occupied by `Kentucky`.

```text
visible      ... [ South Dakota ] Senate ... earlier he was a member of the |
training     ... [ Kentucky     ] Senate ... earlier he was a member of the |

previous     Kentucky      House of Representatives from 1978
new          South Dakota  House of Representatives from
```

The two-token state name shifts the rest of the answer by one place. All six new
positions agree with the author. This kind of change is risky. Exchanges with
unequal widths gained 24 exact sixes and lost 49 on test.

## What the writer knows

We use the [same Wikipedia introductions](../../../corpus/README.md), with
6,249,159 training pages. For each opening, keep the same prior choice between
the longest observed suffix and the [two aligned ends](../../single/README.md).
Where the alignment supplied the answer, take the training site selected by
[Tie](../plan.md), including single witnesses. Consider only the interior J left
after excluding **all** matching edges and the complete suffix of width W. The
same widths are removed on the training side, leaving J′.

1. Find a Collection V of one to five tokens appearing both inside J′ and in the
   proposed answer. Try every Collection U of one to five inside J. Apply the
   same spelling restrictions as for a return of the paragraph opening. Preserve
   any previously inserted opening. The right edge of the visible paragraph
   supplies no answer text.
2. Superimpose the left sides of U and V, then the right sides, using their
   boundaries as new origins. Require at least one agreement inside the earlier
   interval outside U and V. Prefer the greatest total uninterrupted match, then
   the most positions in agreement, then agreement with the earlier origins B
   and C. Identical U and V can win.
3. **After** selecting the best placement, ask whether each side has either an
   immediate matching neighbor inside the two intervals or a preserved
   displacement from its old origin. If so, write U in place of V in the
   proposed reply. Otherwise keep the earlier answer.

For Peterson, both state names are at the very start of the interior. The right
neighbor `Senate` matches. Five farther positions on the right also match at
that displacement. The [plan](plan.md) gives the constraints, tie order and
controls. This procedure builds on
[combining observations at several origins](../../../../symbols.md#4-combining-the-matrices).
We used the earlier test results to motivate the question, chose the procedure
on development and saved the plan and implementation before the new test run.
The pages are reused.

## What changed

| Opportunities for exact six real tokens    |  Openings | Previous |     New | Gains | Losses |
| ------------------------------------------ | --------: | -------: | ------: | ----: | -----: |
| Every test cut                             | 2,774,261 |  200,538 | 200,551 |    78 |     65 |
| At least one possible placement            |    19,408 |      709 |     722 |    78 |     65 |
| After the overlap check                    |    18,700 |      556 |     568 |    66 |     54 |
| Author's six absent from training articles |    14,058 |       37 |      89 |    52 |      0 |
| First change per page                      |     2,658 |       27 |      39 |    39 |     27 |
| First change per proposed return position  |     3,220 |       35 |      46 |    46 |     35 |

The screen for previously unseen sixes is retrospective. It searches all
[3.56 billion training article tokens](../../../corpus/articles/README.md). If a
literal training response happens to be exactly right, that cut cannot be in
this subset. All 65 losses occurred where the answer had been seen. There were
26 gains there. After also excluding whole introductions and runs of 32 tokens
shared with training, 42 unseen sixes were gained across 20 pages.

Overall this is a **net gain of 13**, much smaller than the 47 on development.
Among 4,070 changed six-token replies on test, 3,927 changed one wrong answer to
another. There were net gains on 46 pages and net losses on 32.
[Exhaustive enumeration](test-audit.txt) found only 118 misses recoverable by
any of the proposed exchanges on those witnesses. Of these, 87 had at least one
placement satisfying the two-sided requirement. The writer found 78 of those 87
but sometimes changed an already correct answer.

Of 1,504 changed decisions with six real words left and all positions leading to
the exchange correct, the first token at the proposed exchange went from 141 to
343 correct. On 1,453 of those, the full U fit. The exchange was exactly right
through U on 286. Across **all** cuts the first position including End gained
212 and lost 50.

## Which constraints helped?

The following comparisons include the earlier response wherever the indicated
procedure would leave it unchanged.

| Decision on 19,408 test openings                                | Exact six | Gains | Losses |
| --------------------------------------------------------------- | --------: | ----: | -----: |
| Prior Tie response                                              |       709 |     0 |      0 |
| **Primary exchange**                                            |       722 |    78 |     65 |
| Omit final two-sided check                                      |       642 |    83 |    150 |
| Rank total signed matches first                                 |       719 |    69 |     59 |
| Same without the two-sided check                                |       537 |    74 |    246 |
| Consider only single words for U and V                          |   **746** |    53 |     16 |
| Require a preserved displacement from B or C                    |       743 |    64 |     30 |
| Require two immediate matches inside J                          |       700 |    34 |     43 |
| Check both sides before ranking                                 |       701 |    81 |     89 |
| Same, ignore scattered matches in ranking                       |       704 |    80 |     85 |
| Same, count common Masses irrespective of distance on each side |       694 |    74 |     89 |
| Use the next eligible U of the same width, cycling through J    |       652 |     7 |     64 |

Moving the **source** of the exchange to the next eligible placement, while
keeping the site and widths, lost 76 and gained six against the primary rule.
The particular positions mattered. Yet the evidence for using distant agreements
when choosing between already acceptable placements was weak. Under the
restriction applied before ranking, signed agreement gained 20 and lost 13
relative to unpositioned matches and gained one and lost four relative to
contiguous agreement. And the single-word restriction did better than the
primary rule on test despite its smaller development gain.

## What goes right and wrong?

- At [Normandy High School](https://en.wikipedia.org/?curid=5786259), the
  previous study gave the wrong answer at cut 27. Four **author-supplied**
  positions later the training witness mentions
  [Edinburg](https://en.wikipedia.org/?curid=23170068) after `school in` where
  the opening has `Parma`. The answer goes from `school is part of the Edinburg`
  to `school is part of the Parma`. These six were absent from training
  articles. This is a new request with the earlier words supplied.
- On [New Juaben](https://en.wikipedia.org/?curid=4143325) a training passage
  about [East Akim](https://en.wikipedia.org/?curid=4142506) uses `Kibi` in a
  parenthetical list of capitals and again after `had`. The aligned word in the
  list is `Koforidua`. Three different cuts recover the **same** later
  occurrence. The first-position and first-page checks guard against treating
  these as independent returns.
- At [Bagh Dehuk](https://en.wikipedia.org/?curid=41401955), a
  [training witness](https://en.wikipedia.org/?curid=41402245) gives the right
  reply `in the central district of Mehriz`. Two old displacements and a single
  earlier match support a three-token replacement beginning with `as`. Only its
  first token fits this cut. The output ends `district of as`. Across all
  partial exchanges on test, two were gains and 22 losses.

Examples are from Wikipedia contributors, November 2023, inspected after
scoring. Display capitalization is restored. The measurements use case folding
and include punctuation. Positions can identify two phrases serving a similar
purpose, while the shared pattern alone cannot establish the facts of a specific
article.

See the [record guide](reproduce.md) and complete counts for
[development](dev-report.txt) and [test](test-report.txt).
