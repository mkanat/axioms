# Writing after one's own answers

A six-position reply chosen now and six successive one-position choices use
different evidence. The latter change the visible Masses before each new
question. The [paper](../../../../symbols.md#position-vs-mobility) gives us a
reason to ask whether the resulting position can still be observed and used
again. The [short example](../demo.md) shows how a successful transfer can make
the next decision harder.

## What changes at each step?

The [comparison](plan.md) keeps the training observations fixed and asks six
writers for their next **six** positions. Then take their first word, append it
to the prompt, run each writer again on its own new opening and repeat. Stop
after six, End or silence. The successive reply never sees an additional word
from the author. For an individual opening the two methods necessarily agree on
the first Mass.

| Name   | Source of observations                                                                     |
| ------ | ------------------------------------------------------------------------------------------ |
| `one`  | [Longest exact ending](../../literal/)                                                     |
| `gap`  | [One differing position](../gap/), using Main for whole and Firm for column, otherwise One |
| `move` | [Return of a differing Mass](../exchange/), otherwise Gap                                  |

A whole vote takes the most common reply, counting through any earlier End. A
column vote takes the most common Mass and keeps the supporting sites for the
next vote. The suffix `_each` means we start over after each word. The
`one_column` and `one_column_each` replies must be identical. Appending the
first winning Mass extends the longest literal ending by one. A still longer
match would imply an earlier match longer than the one already found. The
surviving training sites are therefore exactly the sites that supported the
first answer. The [writer](record.hpp) checks this identity on every opening.

Use three populations. The broad sample selects about one opening in 1,024. The
other two take the first confirmed whole or column transfer on each article.
These groups can overlap. They are deliberately enriched in repeated placements.
Select them before checking how many positions remain.

## Reading the comparisons

- `summary` counts exact answers at one, two, three and six, plus the separate
  question of six or through any earlier End. Only one includes immediate End
  among the fixed lengths. `fresh` counts complete proposed sixes absent from
  training. `repeated` detects adjacent copies of any nonempty block of words
  within the reply. Neither property determines whether a reply is appropriate.
- `pairs` compares two decisions on identical openings. `changed` compares only
  the positions being scored. Article signs count net gains and losses.
- `events` follows the first marked return in the original whole reply.
  `writer_x` counts the original spelling at that position even if the new
  writer had a different reason for using it. `confirmed_same` requires the same
  earlier position to be confirmed again. `right_here` concerns that single
  Mass, irrespective of earlier agreement. A missing position after End cannot
  count as a correct Mass.
- The [fixed-prefix check](interval.md) adds exactly the originally proposed
  words preceding the first later mark to the visible opening. Its `effects`
  table varies the permitted origins and the right edge of the reply separately.
  `prior` keeps the original possible differences. `all` also allows a new
  difference at what had been the final position. `rest` asks only for the
  original positions still unconsumed, `six` a new six. `confirmed` requires
  support for a transfer from the same earlier position. The start of the free
  writer's reply can already differ in `changed_prefix`.

Use the [interactive command](show.py) or the
[full running instructions](../reproduce.md). See also the
[independent checks](check/) and the [linked-position follow-up](../repeat/).
