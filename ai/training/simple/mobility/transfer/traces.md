# Following two constructions one position at a time

These traces were chosen after the
[Simple calibration results](results/calibrate/construction.tsv). They
illustrate [how the writer uses several origins](construct.md). The first has
the right next word. The second has a plausible name which disagrees with the
authors. Both expose how little a shared position can say about the rest of a
continuation.

## A correct word at seven positions from an earlier origin

Consider the
[Rikkokushi introduction](https://simple.wikipedia.org/?curid=350394),
calibration page 2,766 after token 23. Its last seven positions are
`these six books chronicle the mythology and`. The widest observed ending is
`the mythology and`. Four training sites have four different next words. Literal
order favors `legends`. The simpler test of counting directly after `and` favors
`religion`.

Inspect earlier Masses independently. A check in the table means that the
candidate has occurred at the indicated positive offset after that origin in
either training edition. The four votes in the first column below are still tied
at the original width. Counts after `and` use all training rows.

| Candidate | Votes at width 3 | After `and` | `chronicle` +4 | `books` +5 | `six` +6 | `these` +7 |
| --------- | ---------------: | ----------: | -------------- | ---------- | -------- | ---------- |
| legends   |                1 |          17 | ✓              |            |          |            |
| folklore  |                1 |          31 |                | ✓          |          |            |
| religion  |                1 |         127 |                | ✓          |          | ✓          |
| history   |                1 |          95 |                | ✓          | ✓        |            |

The two strongest candidates each have two checks. The two checks for `history`
come from articles on the
[Books of Kings](https://simple.wikipedia.org/?curid=119906) and
[Stratovarius](https://en.wikipedia.org/?curid=174371). In round two, `this` was
admitted as a partner of `these` on eleven training articles. Another ordinary
article about [sports video games](https://en.wikipedia.org/?curid=387562)
contains `this genre has been popular throughout the history`. The last word
sits seven places after `this`. This supplies one more vote in the row for
`history`, breaking the tie. It supplies evidence of a possible position from an
unrelated topic.

The writer continues `history of the kʼicheʼ people of`. The author continues
`history of japan from the earliest`. The writer had access to a literal site
ending in `the mythology and history` under
[Popol Vuh](https://en.wikipedia.org/?curid=92556). Recovering the next word
still leaves the subject of that history open.

## A coherent wrong attribution

The [Danton's Death introduction](https://simple.wikipedia.org/?curid=858136) on
calibration page 6,966 ends its first eleven tokens with `play written`. These
are the decisions leading to the [panel example](panel/README.md). After each
new word the writer tries to align at a width still attested by two pages. The
number of sites for the winning next word can be smaller.

| Ending used for alignment | Sites | Most frequent next Masses | Chosen     |
| ------------------------- | ----: | ------------------------- | ---------- |
| play written              |    23 | by, in (11 each)          | by         |
| play written by           |    11 | norwegian, verne (2 each) | norwegian  |
| written by norwegian      |     3 | playwright (2)            | playwright |
| norwegian playwright      |     3 | henrik (2)                | henrik     |
| henrik                    |    78 | ibsen (5)                 | ibsen      |
| henrik ibsen              |     5 | comma, period (2 each)    | comma      |

Both leading words at the first step satisfy all four additional literal
positions. Direct counts after `written` favor `by` by 3,698 to 673. At the
second step three of the four additional origins already support `norwegian`,
compared with zero for `verne`. The two sites voting for `norwegian` are both on
**one** training subject,
[A Doll's House in ordinary English](https://en.wikipedia.org/?curid=3144) and
[its Simple counterpart](https://simple.wikipedia.org/?curid=858212). Both also
supply the next two words. Requiring the ending to occur on multiple pages
allows a single subject to determine the next word at that ending. This
distinction matters whenever the two editions share text.

The resulting new six are `by norwegian playwright henrik ibsen ,`. They fit the
local form well enough for all three blinded readers to accept that form and
sense. The source instead names Georg Büchner. This case exposes a failure of
attribution even with several agreements about possible positions.

The case-folded fragments use the ordinary and Simple English Wikipedia
contributors'
[November 2023 texts](../../../corpus/simple/README.md#sources-and-credit). The
page links identify the contributing articles and can reflect later edits.
