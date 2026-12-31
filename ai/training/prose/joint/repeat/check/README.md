# Does a repeated origin find new evidence?

**Every witness found after a marked transfer in the rehearsal was an earlier
voter.** The shifted alignment recovered 95 earlier training positions on 28 of
the 29 generated openings. This is a consequence of the geometry in these
examples. A third occurrence of the same Mass can change the result.

The [experiment](../plan.md) takes the
[paper's idea of aligning by Mobility](../../../../../symbols.md#alignment-by-mobility)
and uses the same change of spelling at several positions. The [checks](plan.md)
below use the small [rehearsal](../../../files.md) of 6,000 training articles
and 500 development articles. These counts describe the implementation and its
behavior on those articles.

## Following the original voter

Let L be the number of aligned positions in the first vote, d the distance from
the next position to the changed Mass X, and j the number of positions appended
through the first marked return of X. At the new opening, the original training
donor has advanced j positions too.

If the last L+j positions contain X exactly twice, restricting a repeated match
of at least that width to the original L leaves **one** difference, at d. Every
such site must therefore have voted in the original alignment.
[The reverse check](retained.md) determines precisely which original sites reach
that width. It requires agreement on the inserted words, the return of each
site's own Y at j and absence of that Y at fixed positions.

The [address check](retained.py) found two Xs in all 29 intervals. Across those
29 decisions, 98 of the 338 original voting sites satisfied the reverse check.
One decision had d = 31 and j = 6, putting the earlier occurrence at distance
37, outside the initial search of 32 positions. Its three sites were unavailable
to the repeated search. On the remaining 28 openings the repeated-origin vote
contained **exactly the predicted 95 sites**. All 28 kept the original winning
donor, 25 elected it again and 21 had different Ys across different articles.

The Last free control can keep the same physical donor at width d+j−1,
immediately before the older difference stops the match. It retained that site
in all 29 cases, including the width-36 case. It elected it again 23 times. Thus
recovering the original donor can be common even without a second changing
position in this control.

### A third X changes who can vote

Take the visible opening `X 11 X 12`. Give each of the following training rows
its own page.

| Training row           | Initial width with one change | Width after appending 13 X with the same change at each X |
| ---------------------- | ----------------------------: | --------------------------------------------------------: |
| `X 11 21 12 13 21 14`  |                             4 |                                                         5 |
| `X 11 22 12 13 22 14`  |                             4 |                                                         5 |
| `23 11 23 12 13 23 15` |                             3 |                                                         6 |

The first two rows agree on the transferred continuation `13 X 14`. The third
loses initially because both X positions differ. Once `13 X` is supplied, only
the third row aligns at all six positions. The earlier literal X in the first
two rows prevents the required change at every X. The newly admitted row
supplies **15** instead of 14. This is a constructed possibility. It has no
author answer. A separate [test](test_reader.py) shows that adjacent unknowns
can leave both literal One and Last free silent while the repeated vote has a
witness.

## Independent replay and scoring

The [reader](reader.py) intersects the possible endpoints of **all** affordable
fixed intervals. It replaces every X at each candidate width, then recounts the
controls at the largest accepted width. The [replay](replay.py) reconstructed
all earlier ballots, first marked returns and membership flags from training
positions and the visible prefixes. It matched every field of 75,481 ledger
records and every coverage cell. The [C++ probe](probe.cpp) agreed on Last free
and all repeated ballots using isolated prefixes with unrelated words beyond the
visible span.

| Opening group                   |   Cuts | Earlier X within 32 | Searched | Matched | With extra loose sites |
| ------------------------------- | -----: | ------------------: | -------: | ------: | ---------------------: |
| All visible                     | 75,452 |              19,418 |   18,784 |      48 |                     13 |
| Unknown last X, included above  |  4,458 |                 400 |      398 |       1 |                      1 |
| First marked return per article |     29 |                  28 |       28 |      28 |                      3 |

Among the 48 visible alignments, four changed at least three occurrences and one
extended beyond width 32. The [scoring check](score.py) matched all numeric
fields of the 246 paired comparisons and three population totals. In the 48, the
next Mass including End matched the author 32 times. Last free matched 30 times
and the loose vote matched 31 times. Only 13 cases supplied any additional loose
sites. The repeated vote gained three and lost two against the loose vote in
those cases.

Of the 29 generated starts, five passed the author's End before a new target
could be observed. This leaves 24 observable starts, 23 with a repeated
alignment. Six of those 23 still matched the author through the supplied prefix.
Fifteen of the 28 alignments had some of the original six positions left to
supply. All 15 new replies agreed with the unused positions. Only 12 of those
comparisons also had an observable author continuation, and five of the 12
matched it. Agreement with an earlier proposal and agreement with an author are
different questions.

## Reproduction

After preparing the rehearsal and the [repeated-origin outputs](../plan.md), run
these commands from the repository root. The 14 synthetic checks include 5,460
nonempty prompts of lengths one through six over four symbols. Each is compared
with an exhaustive scan of all training endings on a tiny tape and with the C++
writer.

```sh
python3 -m unittest ai.training.prose.joint.repeat.check.test_reader
python3 -m ai.training.prose.joint.repeat.check.replay
python3 -m ai.training.prose.joint.repeat.check.retained
python3 -m ai.training.prose.joint.repeat.check.score
python3 -m ai.training.prose.joint.repeat.check.sample pilot
```

The last command rehearses the [stratified sample](sample.py) and requires the
[literal catalog](../../../literal/live.md). It checked 106 distinct starts
after combining the overlapping groups. Seven used a shared large literal vote.
The full rehearsal replay above recounts every literal vote directly.
