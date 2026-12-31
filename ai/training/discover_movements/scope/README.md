# Which words move with the coat?

Give the writer one of these two sources and ask it to finish the same new
opening, **Rosa gave the coat**.

| Source                                    | Intended continuation     |
| ----------------------------------------- | ------------------------- |
| Rosa gave me the coat with a smile.       | to me with a smile.       |
| Rosa gave me the coat with brass buttons. | with brass buttons to me. |

The [initial writer](../README.md) puts `to me` at the very end in both cases. A
second observed movement offers a way to separate a final Collection from what
came before. Our first attempt to use that movement had a striking success on
the very examples that motivated it. On fresh pairs it recovered both complete
responses in **6 of 48**. Adding evidence from the other end of the Collection
raised this to **21 of 48**. A simpler use of the words found before commas
already got 18 pairs.

## Where the initial method broke

In our [earlier challenge](../challenge.md), the writer got both complete
restatements on 29 of 32 pairs ending just after the exchanged material and zero
of 32 with a few additional words. In 2,337 of the 3,040 training observations
of A B C D → A C x B D, D was just a period. The writer frequently took
**everything** through the penultimate word as part of C.

The search had independently found this other movement, shown here with a period
chosen as above.

```text
T , S .  →  S T .
```

The training inventory contains 1,199 such changes with 860 distinct T. If a
final phrase T had moved in that way elsewhere, might it stay outside the other
movement? Try every length at the end of the source before the period. Remove
that interval, try the insertion on the shorter utterance S with its period,
then restore T before the period in the result. Require the visible opening to
remain intact and the shorter movement to have D equal to the period. If no
proposed T has evidence, keep the original answer.

Our **combined** rule prefers the T with the most complete movements of its own,
then the most movements with this initial word and width. Resolve ties by the
shortest interval. On the earlier examples this recovered both restatements on
22 of the 32 pairs that had failed and retained 29 of the other 32. But
inserting immediately after the visible opening also got 51 of 64 pairs. Merely
using the frequency of the widths got 50. With one fewer word visible, combined
still got 51, width got 5, and counting the first word at that width in ordinary
openings before a comma got 49. These are exploratory comparisons on the design
examples.

## A fresh comparison

Four new agent sessions following the [author instructions](authors.md) supplied
48 pairs, both members sharing a visible opening and a source through the same
word. The first member ends with circumstances of the action. The second ends by
identifying the object. In 24 pairs the two added phrases begin differently. In
24 others they begin with **the same Mass and have the same length**. No such
category information goes to the writer.

Four more agent sessions made [blind comparisons](reader.txt), two per source.
Each saw one side per pair. They saw the proposed and alternative orders in
opposite positions. Both readers preferred the intended order in 73 of 96 cases.
Both allowed either in 14, and one preferred the intended order while the other
allowed either in 9. In 26 pairs all four judgments favored the authors'
choices. These are preferences among two specific alternatives, from agents of
the same model family. Other wordings can also work.

The [plan](plan.md) fixed comparisons after the earlier exercise, before
evaluating the new [pairs](pairs.tsv) and [votes](votes.tsv). Every source and
intended answer was absent as a complete stretch in training and at least two
positions away from any training row of the same length.

| How to recognize T                                      | First member /48 | Second /48 | Both /48 | Both, same start and width /24 | Both, unanimous /26 |
| ------------------------------------------------------- | ---------------: | ---------: | -------: | -----------------------------: | ------------------: |
| Original                                                |                0 |         42 |        0 |                              0 |                   0 |
| Insert immediately next                                 |               43 |          0 |        0 |                              0 |                   0 |
| Width alone                                             |               40 |          0 |        0 |                              0 |                   0 |
| First word and width in ordinary openings before commas |               37 |          1 |        0 |                              0 |                   0 |
| First word and width in movements                       |               32 |         11 |        6 |                              0 |                   4 |
| **Combined**, full movement then first word and width   |               32 |         11 |        6 |                              0 |                   4 |
| Full movement only                                      |                8 |         42 |        8 |                              1 |                   5 |
| Last word and width in movements                        |               16 |         39 |       13 |                              4 |                   8 |
| Entire T in openings before commas                      |               18 |         39 |       18 |                              4 |                   9 |
| Both edges in ordinary openings                         |               26 |         25 |       16 |                              8 |                  10 |
| Both edges in movements                                 |               14 |         41 |       13 |                              2 |                   8 |
| **Cross**, first in movements and last in openings      |               26 |         32 |       21 |                              8 |                  13 |

For the last three rows take the count for the whole interval first, from
openings in the first case and from movements in the other two. Then compare the
smaller of the counts for the two edges, each at the proposed width. Ordinary
openings come from distinct training rows of 4–16 tokens ending in a period with
the interval immediately before a comma and at least two more tokens before the
period. This leaves enough room for the interior utterance. The initial word
alone treats the two three-word endings of the coat examples alike.

The table counts entire restatements, down to the inserted Mass. Cross got the
order correct on 25 pairs if we ignore that word, and reversed both intended
placements on two pairs. Hiding one more word of the opening kept 21 pairs
exact. With no opening at all, cross got 13 and whole T in openings got 14. The
comparison also reports five additional controls in [the code](derive.py),
including using the same T at the end of a training utterance that occurs
separately without it. That one got 9 of 48 pairs. Requiring all four readers to
allow the intended orders keeps all 48 pairs.

## Trace the evidence

For the coat, `gave` supported `to` 184 times and `on` once. Neither
`with a smile` nor `with brass buttons` occurred as a whole moving T. Just one
movement had a three-word T starting with `with`. At the other edge, `smile`
ended a three-word opening before a comma nine times, and `buttons` zero times.
Cross therefore took `with a smile` out before rewriting and left
`with brass buttons` inside the moving Collection. Simply using whole openings
also worked, with counts three and zero.

A counterexample uses `Henry sold his neighbor the cottage near Christmas` and
`… near Dover`. The two-word opening ending in `Christmas` had 16 observations
against none for `Dover`. No observed movement had a two-word T beginning with
`near`. Cross therefore left both phrases beside `the cottage`. Both readers
preferred moving `to his neighbor` before `near Christmas`. Another example
distinguished `without delay` from `without dressing` correctly, but chose
`for Grace` in place of the requested `to Grace`.

On ordinary examples the gains largely disappeared. A
[retrospective check](observed.py) reused the original Tatoeba test requests.
With the source alone combined fell from 150 to 116 of 218 and cross to 118.
With the opening too, the counts were 166 of 219 for the original, 167 for
combined and 166 for cross. Whether an interval _can_ move somewhere else leaves
a further question about whether it _should_ move here.

## Reproduce

Prepare the [main inventories](../README.md). The comparison uses the committed
author requests and reader judgments. [panel.py](panel.py) documents their
assembly and blind assignment.

```sh
python3 -m ai.training.discover_movements.scope.explore
sha256sum -c ai/training/discover_movements/scope/before.sha256
python3 -m ai.training.discover_movements.scope.compare
python3 -m ai.training.discover_movements.scope.observed
python3 -m ai.training.discover_movements.scope.trace "Rosa gave the coat" \
  "Rosa gave me the coat with a smile ." \
  "Rosa gave me the coat with brass buttons ."
```
