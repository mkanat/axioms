# Keep the opening after writing the closing

> as your life was worth to pass from one car

In pg52357, paragraph 1,388, the next words were **to another**. The
[earlier writer](../README.md) had a good reason to write `to`. With `pass from`
as origin and `one car` intervening, the applicable column closed with `to` in
48 of 138 opportunities. The direct suffix favored `and`, three of 12.

After writing `to`, the direct column suggested `the` (17 of 83). Looking back
to `pass from` also gave `the` (64 of 198). But in 39 of those 198 observations,
the gap after `pass from` **began with one**. Of these 39, 29 had `another`
after `to`. The writer produced `to another , and the other`. The author put a
period after `another`.

A completed interval can be a useful new origin. That applies both when the
writer provides the closing word and when the reader supplies it.

## Two different requests

The [plan](plan.md), [observations](evidence.py), [writer](write.py) and
[scoring procedure](score.py) were [fixed](frozen.sha256) after development and
before scoring two further panels of books. The [paper](../../../symbols.md)
motivates realigning at a new origin and using Collections as symbols. The
particular counting and competition procedures are tests of those ideas.

Keep the first experiment's observation books B and all 2,336 restricted pairs
U, z. In a Collection `U G z`, U is the opening word or pair, G is one to eight
intervening tokens ending in x, and z is the first closing Mass. For instance,
U = `pass from`, G = `one car`, x = `car` and z = `to`. Keep the same
[passage screen](panel.py) against B, PG-19 dev and test, and all earlier
reserved books. Each panel below starts with 256 books at the next ranks in the
same digest order.

| Panel  | Books kept |     Tokens | Eligible parent requests | Generated z | Visible z |
| ------ | ---------: | ---------: | -----------------------: | ----------: | --------: |
| Third  |        236 | 18,762,070 |               14,485,172 |      39,529 |    54,646 |
| Fourth |        232 | 18,713,447 |               14,519,826 |      39,262 |    53,503 |

- **Generated z.** Start at x. Use every prompt where Firm's fraction beats
  Local's, including agreement on the spelling. Keep Firm's U and z. Only 13,173
  and 13,335 first predictions were correct. Every continuation score includes
  the failures.
- **Visible z.** Start at an actual closing in the prompt. Look for U at any
  permitted distance, preferring a longer U, then a nearer one. Require a known
  letter-only x and at least four tokens before z. This can include many
  closings the writer would have missed.

These populations can overlap. All rules receive the same z within a task. After
z write up to five more Masses, stopping at paragraph End. At every step T
contains just the Masses this rule has written since z.

## Does the earlier U still matter?

**Local** uses the ordinary suffix of up to three tokens. **Pooled** takes all
first arrivals of z following U with any G. Require the entire T after z and
inspect what came next. The top spelling needs witnesses in two books and at
least eight observations of the context. Use it only if its fraction beats
Local's. **Start** further requires the same first Mass in G as in the prompt.
With insufficient support use Pooled. This is one way to preserve a specific
relationship across a changing interior.

Counts below give exact agreement through the first position **after z**. With a
generated closing that requires two correct tokens. The same-z control uses any
opening known to close with z, counting each occurrence of z once. The wrong-end
control looks up the last interior Mass in the column indexed by the first.

| Rule                                   | Generated, third | Generated, fourth | Visible, third | Visible, fourth |
| -------------------------------------- | ---------------: | ----------------: | -------------: | --------------: |
| Just z and T                           |            2,470 |             2,535 |          7,918 |           7,664 |
| Local                                  |            2,782 |             2,871 |         10,445 |          10,315 |
| Any opening closing with z             |            2,846 |             2,884 |         10,592 |          10,385 |
| Pooled without competing by fraction   |            3,248 |             3,383 |         10,839 |          10,640 |
| **Pooled**                             |        **3,283** |         **3,437** |     **11,784** |      **11,643** |
| Same length of G                       |            3,277 |             3,428 |         11,792 |          11,689 |
| Same final role of x learned elsewhere |            3,285 |             3,417 |         11,779 |          11,649 |
| Same x                                 |            3,297 |             3,462 |         11,849 |          11,748 |
| Wrong end                              |            3,286 |             3,440 |         11,797 |          11,672 |
| **Start**                              |        **3,315** |         **3,467** |     **12,003** |      **11,890** |

Retaining U gave most of the gain. In the generated task, Pooled beat Local in
151 books and lost in 23, then beat it in 149 and lost in 22. Remove the three
best closing spellings for Pooled, `and`, `or`, `to`, and the net gains fall
from 501 and 566 to 129 and 133. In the visible task the corresponding changes
are 1,339 to 419 and 1,328 to 363.

Start gave 32 and 30 extra hits over Pooled when generating z, 219 and 247 with
z already visible. At the latter positions some benefit came from **which end**
we aligned. Start beat Wrong end by 206 and 218. A repeated position is useful
evidence for a particular continuation. It need not imply that the interior
words have the same Meaning.

## Keep using that Collection

Exact matches through each indicated number of Masses from the original prompt
follow. A correct early End counts as completion. Once uses Start for the first
Mass after z, then Local. All the other columns realign at each step.

| Generated z | Rule          |     2 |   3 |   4 |  6 |
| ----------- | ------------- | ----: | --: | --: | -: |
| Third       | Local after z | 2,782 | 319 |  92 | 40 |
|             | Once          | 3,315 | 366 |  99 | 47 |
|             | Pooled        | 3,283 | 392 | 116 | 52 |
|             | Start         | 3,315 | 403 | 114 | 54 |
| Fourth      | Local after z | 2,871 | 282 |  82 | 31 |
|             | Once          | 3,467 | 345 |  93 | 41 |
|             | Pooled        | 3,437 | 370 | 109 | 45 |
|             | Start         | 3,467 | 376 | 106 | 42 |

| Visible z | Rule   |      1 |     2 |   3 |   5 |
| --------- | ------ | -----: | ----: | --: | --: |
| Third     | Local  | 10,445 | 1,656 | 530 | 165 |
|           | Once   | 12,003 | 1,887 | 560 | 184 |
|           | Pooled | 11,784 | 1,921 | 612 | 204 |
|           | Start  | 12,003 | 1,998 | 624 | 223 |
| Fourth    | Local  | 10,315 | 1,589 | 476 | 140 |
|           | Once   | 11,890 | 1,795 | 505 | 172 |
|           | Pooled | 11,643 | 1,832 | 554 | 174 |
|           | Start  | 11,890 | 1,923 | 568 | 186 |

**Six actual tokens are much harder.** Among 37,216 and 36,995 generated
requests with at least six tokens available, Start reproduced six tokens 7 and 4
times. Nine of the eleven were standard production credits or publication
notices. For example the same note about faithfully replicating the text
appeared in four books. A second [audit](audit.py) kept only the middle 80% of
each book by paragraph index and full-length references. In 31,217 and 30,747
requests, Start still improved exact matches through three tokens from 197 to
264 and 179 to 235. Through six, Start got two and zero. Local after z got one
in each panel.

## Can both new adjacencies work?

Where the proposed x z was absent in B, Start got both first tokens right in 82
of 1,918 and 92 of 2,099 attempts. Local after the same z got 49 and 59. For
example, `either by the Burgundians` in pg19488 led to `or by the` in both the
author and Start's text. The next word was `Armagnacs`. Start wrote `people`.

The next step tests a different possibility. If Masses at +1 from U also tend to
appear at +1 from z, try writing **this prompt's** first interior Mass. Repeat
at corresponding positions while there is evidence. Require at least four
matches across three different spellings and three books, and a higher fraction
than Local.

At `Twixt tweedle dum` in pg47943, Firm wrote `and`. Out of 270 relevant
observations of `twixt … and`, the same letter-only Mass followed each end 52
times across 23 spellings and 23 books. Examples include `twixt ship and ship`
and `twixt rosy dawn and rosy`. This fraction beat the direct leader `the` after
`and`, 204,060 of 2,701,815. Copy wrote **tweedle**, which was correct. Both
`dum and` and `and tweedle` were absent in B. Copy then supplied a comma where
the author wrote `dee`.

This was the only successful generated double novelty in **228 and 273**
attempts. Overall Copy gained 26 hits over Local after generated z on the third
panel and lost 31 on the fourth. With z visible the net was +83 and +26, against
−24 and −22 when counting from the other end of G. Keeping the original fraction
but supplying the opposite donor instead gave −389 and −422. The example
establishes possibility. It gives little confidence in unrestricted copying.

## An objection to the first word

In the earlier panels we saw a cost when changing Local after an exact U G that
had always continued differently. We tested this observation on the fresh
panels, separately from all the continuations above. Here we score only the
position of z on those same 39,529 and 39,262 generated requests.

| First decision                                       |  Third | Fourth |
| ---------------------------------------------------- | -----: | -----: |
| Original Local before z                              |  8,243 |  7,978 |
| Firm                                                 | 13,173 | 13,335 |
| Keep Local whenever x z is unseen                    | 12,901 | 13,029 |
| Keep Local when U G was observed and U G z never was | 13,620 | 13,689 |

The more specific objection improved on Firm in both panels. For the next
experiment, a missing witness can be useful evidence **when there have actually
been opportunities** to see the proposed continuation.

## Reproduce

Run the [parent study](../README.md) first, including its development ledger.

```bash
sha256sum --check ai/training/interval_end/after/frozen.sha256
python3 -m unittest ai.training.interval_end.after.test_after
python3 -m ai.training.interval_end.after.write prompt as your life was worth to pass from one car
python3 -m ai.training.interval_end.after.write prompt as your life was worth to pass from one car to --visible
for panel in next later; do
    python3 -m ai.training.interval_end.after.panel "$panel"
done
for panel in dev next later; do
    python3 -m ai.training.interval_end.after.write "$panel"
    python3 -m ai.training.interval_end.after.score "$panel"
    python3 -m ai.training.interval_end.after.audit "$panel"
done
sha256sum --check ai/training/interval_end/after/results.sha256
```

The local TSV files under `tmp/symbols/interval_end/after/` include each rule's
continuations, changes and per-book results. The development audit checks the
original first-step and continuation ledgers and independently enumerates the
visible closings.
