# Checking the four-word completions

Run from the repository root after generating the
[Collection](../collections.md) and
[free-writer](../checks.md#which-parts-can-be-copied) decisions and reports. The
tests use synthetic words. The replay reads the equal-title openings, clean row
lists, private decisions and public tables. It writes no article text.

```bash
python3 -m unittest ai.training.simple.reading.verify_construction.test_replay
python3 -m ai.training.simple.reading.verify_construction.replay dev calibrate
```

The [replay](replay.py) shares file readers, the fixed shuffle and the original
exchange selection with the [independent packet audit](../audit/). It imports
neither the writer nor its scorer. It checks that the two versions of each
article give identical visible positions and words, including every possible
four-digit ending. Only the visible Simple prefix and these masked ordinary
windows reach the choice rule.

The [placement check](placements.py) rebuilds the training pairs and the strict
reciprocal decisions in B. A spelling at a signed position earns support when it
occurs in a second article with the same pattern. Each supported observation
marks a set of patterns, stored with one bit per pattern. As each visible
position is checked, a pattern reaching at least **k** matches can advance to
**k + 1**. Descending order prevents a position from counting twice. The
[tests](test_replay.py) compare this procedure to direct counting for all 4,096
ways to specify eligible patterns and three observations over three patterns.

Two top patterns giving the same three words at the same origin count as one
answer. Movement requires every such pattern to change at least one offset. The
replay separately counts answers where some of these patterns move a word and
others keep all offsets. A tie across origins or across different words requires
abstention.

The [score check](scores.py) takes the ending from each source in turn and
requires both resulting four-word sequences to be exact. It searches the full
ordinary openings for consecutive runs, checks triples against all equal-title
Simple training openings including repeats, and reconstructs the ordered free
prompts to compare both versions of each reply.

## Development results

The replay agreed on all 12 methods for all eligible articles. Each partition
also matched in all 144 score rows and 180 paired comparisons. The last two
columns cover the principal rule, `move`.

| Partition | Articles | Decisions | Exact | Exact with a changed offset |
| --------- | -------: | --------: | ----: | --------------------------: |
| dev       |      525 |     6,300 |   111 |                           0 |
| calibrate |    2,355 |    28,260 |   587 |                           0 |

No unique answer under `move` had both moving and stationary top patterns. Among
articles where the four-word answer was absent from the source, `move` and
`fixed` succeeded respectively on 4 and 14 of 149 development articles and 18
and 55 of 702 calibration articles. The exchange checks one positional decision
twice. The resulting score says nothing about the truth of an edited statement.
