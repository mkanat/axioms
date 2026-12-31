# Which occurrence belongs to this person?

Start with **Max Born was born in the city of**. The introduction alone gave
`Physics`. Moving through the full article and taking the closest `born` before
a name after `in` gave `April`. The second result used **Born** the surname. In
a different paragraph, two positions point to the same name. **Breslau** is six
steps after `born` and two after `1882`. Requiring this extra agreement before
preferring proximity restores the reference answer. See
[page 61866](https://en.wikipedia.org/?curid=61866) and
[record 61](https://www.nobelprize.org/laureate/61).

We tried this change of origin from [Similarity from Symbols](../../symbols.md)
in four studies.

| Continuation                                                                     | Test                     |                                                          Main result |
| -------------------------------------------------------------------------------- | ------------------------ | -------------------------------------------------------------------: |
| Two different city names for the same person, below                              | 556 people               |                    104 exact pairs, up from 1 in the first paragraph |
| [A full sentence with both cities and both years](transfer/README.md)            | 9,174 players            | 1,998 with all four fields right, up from 271 in the first paragraph |
| [First and last major league appearances](career/README.md)                      | The same 9,174 players   |        1,860 exact different-year pairs, 1,159 exact same-year pairs |
| [Generated cities select state names and complete six fields](regions/README.md) | 8,659 and 1,439 US pairs |                          1,851 and 70 entirely correct continuations |

These are factual continuations with a supplied subject and a narrow family of
openings. The subject's article is available for answering. Each study learns
its recurring positions on other articles, excluding the supplied headings. The
independent record supplies the score. Even a correct continuation can lack
support in the passage that supplied the words.

### How much can we say about the same person?

After scoring the studies separately, we [joined the saved answers](joint.py) by
player and article. Of the 8,659 players with two US locations and both game
years, 7,700 had a matching heading and 3,465 got all eight fields filled. **793
got all eight right** across three requests. These include **288 of 2,772**
players for whom each pair differed (two cities, two states, two years of birth
and death, two game years). Using the simpler rule for the game years after the
first closing parenthesis gives 753 and 255 respectively. These counts describe
a retrospective overlap. The program did not write a single passage containing
all eight fields.

## Two different requests

We asked for a whole name after each of these beginnings.

- **X was born in the city of**
- **X died in the city of**

Each request runs on its own. The method gets no list of possible places, length
of the answer, year, or requirement that the two answers differ. It can abstain.
We scored both name Collections exactly after tokenization and case folding.

The [reference panel](reference/README.md) uses
[Nobel Prize Outreach records](https://api.nobelprize.org/2.1/laureates?limit=2000).
The 556 people have distinct recorded birth and death cities **within each
person**. We removed qualifiers after a comma or parenthesis. Both cities
include the whole remaining label. This is a spelling test. `Zurich` and
`Zürich` count differently. There are no hand-added aliases.

An exact folded heading found 380 of the 556 supplied titles in the
[November 2023 training articles](../corpus/articles/README.md). The snapshot is
incomplete and titles can change. We kept every missing article as two failures.
Another agent selected the subjects without seeing the articles. We developed
the rule on the earlier 30 subjects from [Phrasing](../phrasing/README.md), then
saved the [plan](plan.md), method and [predictions](outputs.sha256) before
opening this panel's scoring key.

| Available observations in the same 380 articles                | Names given | Exact of 1,112 | Both exact of 556 |
| -------------------------------------------------------------- | ----------: | -------------: | ----------------: |
| First paragraph                                                |         224 |             11 |                 1 |
| First 2 paragraphs                                             |         247 |             29 |                 1 |
| First 5                                                        |         442 |            233 |                 5 |
| First 10                                                       |         491 |            284 |                24 |
| First 20                                                       |         552 |            358 |                77 |
| First 50                                                       |         602 |            394 |                97 |
| **Whole article**                                              |     **616** |        **408** |           **104** |
| Keep the opening and substitute another body of similar length |         569 |              9 |                 0 |

That gives **104/556** exact pairs overall, **104/380** among matched headings
and **104/254** when both requests received an answer. Of 342 birth responses
249 matched, and of 274 death responses 159 matched. The program repeated the
same place seven times. No full prompt, with or without its generated name,
occurred intact in any of the 165,133,872 training paragraphs.

The later rows make the main difference. Only three articles had both requested
spellings somewhere in their openings. That number rose to 294 in the complete
articles. The paragraph count includes section headings, categories and list
entries. The [audit](evidence.md) also shows a correct early choice spoiled by a
later paragraph.

## What moved?

We worked directly with written Masses, positions, and Collections. We supplied
article boundaries, the span of the subject in each prompt, decimal widths to
try, uppercase initials for possible answer spans, and the following comparison
rules. We supplied no dictionary of event words, dates or places.

1. In 6,248,737 discovery articles [look for](learn.py) the first two different
   decimal spellings of each width in the opening. Then find each spelling in
   later paragraphs and record which alphabetic Masses occur within eight
   positions. Count one observation per page per word and position.
   Independently perform the alignment in lines of exactly two tokens.
2. For each prompt word outside the subject choose the width with the largest
   support difference. Use the most one-sided prompt word, then look up the most
   widely supported word pointing in the same direction. On these openings the
   procedure picks four digits and the following observed alignments. The two
   short labels lie immediately to the right of their number and often come from
   category lines.

| Later Mass             | Pages near the first number | Pages near the second |
| ---------------------- | --------------------------: | --------------------: |
| born                   |                     179,955 |                 2,415 |
| died                   |                      10,641 |               237,544 |
| birth                  |                       1,705 |                   833 |
| death                  |                       4,395 |                41,507 |
| births, two-token line |                     969,528 |                 1,359 |
| deaths, two-token line |                      17,472 |               647,238 |

3. [Realign](placements.py) on the strongest longer-row words, `born` and
   `died`, near the same repeated numbers. Find uppercase initials between two
   and 24 positions ahead in the same passage. The most widely observed
   lowercase predecessor for both is **in**, on 139,718 and 117,083 pages
   respectively.
4. On a new article, [get the number](write.py) from the corresponding opening
   position, preferring the first matching two-token label if available. Try
   every maximal run of capitalized words after the learned predecessor. Prefer
   joint support on the same occurrence from the event word before it and its
   number on either side. Then prefer the word alone, then the number alone.
   Keep the shortest word distance when present, otherwise the shortest number
   distance, then the earliest occurrence. Count from the nearer end of the
   Collection, within 24 steps. Stop at `. ! ?` or a paragraph boundary.

This gives an operational test of **Meaning**. If `birth` points to the same
earlier position as `born`, can it use the newly observed Mobility of `born`? On
**The place of birth of X was** and the corresponding death request, using the
literal cue alone gets eight exact names. Adding its year gets 219. Moving to
the shared position and back to the other word gets 408, mechanically the same
408 answers as the direct openings. The same mechanism also maps `birthplace` to
the wrong role, and ten of twelve further pairs fail to make the requested
distinction. The [comparisons](evidence.md) show where this limited
interpretation works and where it collapses.

[Reproduce the experiments, tests and source checks.](reproduce.md)
