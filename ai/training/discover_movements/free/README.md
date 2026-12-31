# When does a change of order help predict the next word?

An unfinished sentence rarely comes with a promise that it is time to insert a
word. We tried recognizing that position from the same [movement](../README.md)
that suggested `to` and `for` in restatements. On **2,279,540,850** token
positions in later PG-19 training books, the main test went against this way of
completing. A narrower comparison showed something useful about **where** to
try. Recovering the next several words proved much harder.

## What the reader knows

Suppose a movement in two utterances had this form.

```text
… a B C D
… a C x B D
```

The lower-case a is the last Mass of the initial Collection. The
[first study](../plan.md) identified it as the edge most often giving one
repeated choice of insertion x to the exclusion of others.

1. Keep each a that always took one x across two or more insertion movements.
   Separately collect every B and C observed in these roles. Require every word
   in each retained item to begin with a letter. This gives 90 choices of a, 536
   different B and 1,345 different C from Tatoeba. Use the 1,044 C of two words
   or longer for locating a cut.
2. On encountering **a C** anywhere in a paragraph, try x as the next word. At
   the same cut use the longest C. Do this even if the next position is a
   paragraph end. Examine no future words when deciding to try. Keep the cut
   only when the full a C never appeared together in Tatoeba training or the
   first 1,218 PG-19 training books. These first books supplied 100,039,482
   token positions. Our [plan](plan.md) used them as a pilot.
3. For the primary comparison require **agreement**. The C must also have taken
   x in the movement, necessarily with a different a. A separate check requires
   the earlier order **a B C** anywhere in either earlier source, using a B that
   occurred in that role in a movement. Any such earlier occurrence qualifies
   even if the passage also looks compatible with an unrelated use.

All 27,382 later books were searched. Across them 1,578,745 cuts matched some a
C before excluding repetitions from the earlier sources. Only 28,256 cuts
survived that exclusion, covering 6,591 different openings. The primary
comparison covers **3.37 cuts per million**.

## Exact next Mass

Each entry counts hits. Every method in a row uses the same cuts.

| Visible condition           |   Cuts | Insertion from a | Insertion from C | Always `to` | Nearest in Tatoeba | Nearest in first books | Both book positions |
| --------------------------- | -----: | ---------------: | ---------------: | ----------: | -----------------: | ---------------------: | ------------------: |
| Any new a C                 | 28,256 |            2,598 |            2,412 |       2,429 |              3,112 |                  5,216 |               5,076 |
| Agreement                   |  7,677 |            1,415 |            1,347 |       1,314 |                884 |                  1,483 |               1,527 |
| No agreement                | 20,579 |            1,183 |            1,065 |       1,115 |              2,228 |                  3,733 |               3,549 |
| Agreement, C took only x    |  5,309 |            1,093 |            1,093 |         996 |                551 |                  1,000 |               1,011 |
| Earlier a B C               |  6,001 |              779 |              759 |         756 |                687 |                  1,130 |               1,144 |
| Agreement and earlier a B C |  1,939 |              525 |              517 |         502 |                241 |                    397 |                 430 |
| a and C differ on favorite  | 21,898 |            1,368 |            1,182 |       1,286 |              2,458 |                  4,008 |               3,853 |
| a predicts `to` or `for`    | 15,679 |            1,869 |            1,769 |       1,988 |              1,640 |                  2,949 |               2,934 |

`to` was the most frequent insertion, both with and without the C length
requirement. [Nearest](../../completion/positions.py) can use every known Mass.
We also counted what followed the entire C and what occurred at distance $|C|+1$
from a. The last column uses the highest product of those counts in the first
books, falling back to C when there is no shared answer. With agreement, these
two positions separately gave 1,471 and 1,219 hits. The Tatoeba versions gave
877 and 836, or 820 using the product.

The pilot comparison with the Tatoeba version of nearest had favored x by 157 to
142 on 1,127 agreement positions. In the later books x still won that
comparison. Nearest using the first books was a stronger control. Giving each
distinct opening one vote instead of each occurrence changes the outcome on the
primary comparison. Here we average the fraction correct for each distinct
opening. Books with no eligible cut have no vote in the last column.

| Condition     | Openings | From a | Nearest in first books | Books won / tied / lost by a |
| ------------- | -------: | -----: | ---------------------: | ---------------------------- |
| Any new a C   |    6,591 |  9.21% |                 17.56% | 1,365 / 9,064 / 3,513        |
| Agreement     |    1,892 | 17.73% |                 16.55% | 1,037 / 3,681 / 1,101        |
| Earlier a B C |      852 | 13.50% |                 18.06% | 552 / 3,365 / 864            |
| Both          |      292 | 26.16% |                 17.03% | 414 / 1,035 / 285            |

The first disagreement in book order favoring the insertion on the primary panel
was `sends this book` followed by `to` (PG 4288). The other procedure preferred
a comma. The first disagreement in the other direction was `boil for you`
followed by a comma (PG 4699). The insertion would have added `for` again.

## What did the earlier order really supply?

With agreement and earlier order, predicting `to` **everywhere** gave 502 hits
against 525 for the choice from a. In a [subsequent check](check.py), 1,379 of
the 1,939 trials called for a prediction of `to` from a, accounting for 475 of
the 525 successes. Where a called for `for`, it got 20 of 249, against 23 for
`to`. Most of the benefit came from identifying a place where one common
continuation worked unusually well.

Now take the most frequently observed intervening B in a B C in the earlier
texts, resolving ties alphabetically, and offer **x then that B**. Let nearest
continue from its own answers to the same length. All positions must match,
allowing paragraph end only in the final position.

| Condition                   | Trials | x then B | Nearest in Tatoeba | Nearest in first books |
| --------------------------- | -----: | -------: | -----------------: | ---------------------: |
| Earlier a B C               |  6,001 |       14 |                 96 |                    218 |
| Agreement and earlier a B C |  1,939 |       11 |                 37 |                     69 |

Even choosing perfectly among **all** earlier intervening B after predicting x
could have recovered just 18 of the 1,939. Of those trials, 1,229 offered only
one B. Allowing any of the 536 B from the movement inventory would raise that
upper limit to 122, even letting the desired answer determine the length. An
earlier observed B usually gives the wrong words for the particular speaker,
recipient or other circumstances in the new passage.

## Reproduce

Start with the [training movement inventory](../README.md) and its Tatoeba
index. Prepare [PG-19](../../corpus/README.md), its
[full index](../../completion/README.md) and the
[first books alone](../../bridges/prefix/README.md). The final two commands read
the large index by memory mapping. Our main run took about 77 seconds and
reached 11.3 GiB resident including mapped pages.

```sh
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.pg19
python3 -m ai.training.completion.build_large pg19
python3 -m ai.training.bridges.prefix.index
python3 -m ai.training.discover_movements.free.events
python3 -m ai.training.discover_movements.free.measure --pilot
sha256sum -c ai/training/discover_movements/free/before.sha256
python3 -m ai.training.discover_movements.free.measure
python3 -m ai.training.discover_movements.free.check
```

The [checksums](before.sha256) record the procedure and plan before the later
books were scored. This was an independent range of books for these predictions.
Shared phrases, related editions and reuse of this research corpus elsewhere
prevent treating the trials as independent observations.
