# What changed in the answers?

Start with CH's
[Did you see them leave?](https://tatoeba.org/en/sentences/show/3909915). All
the primary procedures receive `didyouseethemleave?`.

| Divisions used in training and on this input | Answer                 |
| -------------------------------------------- | ---------------------- |
| `didyou see them leave ?`                    | `see them leave .`     |
| `did you see them leave ?`                   | `you saw them leave .` |

Two changes coincide here. The old writer treated `didyou` as a single insertion
it could simply remove. The new one can leave `you` in place and apply a change
of Mass witnessed elsewhere. There were 14 direct alignments of `saw` opposite
`did` and `see` in [training](methods.md).

With OsoHombre's
[statement about Sami](https://tatoeba.org/en/sentences/show/7259866), `extend`
produced `did s ami go to his favorite sushi place ?`. The writer could already
turn `went` into `did` and `go`. But the letter divisions made a name look like
two separate units. Training showed exchanges with both
[`is`](https://tatoeba.org/en/sentences/show/6539363)
([question](https://tatoeba.org/en/sentences/show/6539629)) and
[`will`](https://tatoeba.org/en/sentences/show/6717208)
([question](https://tatoeba.org/en/sentences/show/6375946)), all from OsoHombre.
Those made `sami` a known opening. Across joined the letters of the name, giving
all the correct spaces.

CK's
[Am I just being paranoid again?](https://tatoeba.org/en/sentences/show/6048861)
illustrates what can happen next.

| Procedure | First units | Answer                             |
| --------- | ----------- | ---------------------------------- |
| Initial   | `a m ijust` | —                                  |
| Across    | `am ijust`  | `ijust am being paranoid again .`  |
| Nested    | `am i just` | `i am just being paranoid again .` |

Restoring `am` exposed another opening, `ijust`. Looking for the boundary once
more at that position made a difference to the **order** of the letters.

All linked Tatoeba examples are from the credited authors under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). Output shows
our changes after removing internal punctuation, capitals and spaces.

## The original blind panel

Use the [same readings](../questions/plan.md) of 240 statements and 240
questions. Two AI writers saw each full input with spaces and original spelling.
They had to preserve the proposition, tense, person and negation, and decline
where there was no direct change to make. They agreed on **228 questions and 126
statements**. Score against all of these, including any abstentions by our
procedures. First require every letter in order and the correct final mark. Then
also require every space. This second score still overlooks case and internal
punctuation. An alternative phrasing earns no credit.

| Method                                         | Ask, letters | Ask, with spaces | Tell, letters | Tell, with spaces |
| ---------------------------------------------- | -----------: | ---------------: | ------------: | ----------------: |
| Initial                                        |           94 |               44 |            62 |                32 |
| Raw letters, longest observed exchange         |           44 |                0 |            59 |                 0 |
| Only revise the output                         |           94 |               44 |            62 |                32 |
| Only revise the input                          |          115 |               55 |            74 |                42 |
| Only revise training                           |          113 |               50 |            66 |                34 |
| Only require the usual insertion to be movable |          110 |               49 |            65 |                33 |
| Also revise the input                          |          132 |               63 |           103 |                55 |
| Observed exchanges only                        |          121 |               57 |           107 |                57 |
| Turn                                           |          126 |               60 |           108 |                58 |
| **Extend**                                     |      **144** |           **69** |       **108** |            **58** |
| Adjacent parts without roles                   |          134 |               61 |           100 |                52 |
| Frequent first units                           |          143 |               68 |           101 |                56 |
| Across                                         |          146 |               72 |           108 |                58 |
| Nested                                         |          146 |               74 |           112 |                63 |
| Supplied original spaces                       |          168 |              168 |           112 |               112 |

- **Paired changes.** Extend gained 51 questions and lost one relative to the
  initial writer. It gained 46 statements and lost none. With spaces it gained
  25 and 26, with no losses. The one loss, from
  [rul](https://tatoeba.org/en/sentences/show/12561178), went from
  `did ijust wantto be noble ?` to `do i just wantedto be noble ?`. Better
  divisions of the first unit put the later change beyond the opening chosen by
  this procedure.
- **Coverage.** Extend offered all 240 questions, even the 11 both readers
  declined. It offered 127 statements, covering 124 of 126 agreed requests and
  one of 112 declines. The readers disagreed once in asking and twice in
  telling. Such rows count only toward overall offers. The initial writer
  attempted 227 and 89 of the agreed changes. Its offers on agreed declines were
  the same as Extend's.
- **Literal reuse.** Disallow a success if the entire input or output body
  occurs anywhere within a training row, even inside a word or across word
  boundaries. Extend kept 131 and 89 correct letter strings, including 61 and 42
  with spaces. Initial kept 87 and 49, including 40 and 21 with spaces. The
  denominators still include all agreed requests. This checks exact reuse only.
  Common beginnings, names and almost identical sentences can recur.
- **Authors.** CK contributed 89 of the accepted statements for asking and 73
  questions for telling. For CK, Extend got 56 and 62 correct letter strings
  against 29 and 39 initially. For other or unknown contributors this was 88 and
  46 against 65 and 23.
- **Simpler explanations.** Much of the gain is available with the two changes
  to the input and usual insertion. Frequent first units also came close,
  particularly in asking questions. The table alone gives little reason to
  prefer movement over that last choice for this task.

## A new blind comparison

We wanted to see what happened when the cuts **differed**. We drew 800 new
requests as [planned](plan.md), using only the possible divisions and the source
mark to form five groups. We excluded previously used question-study components
and obtained two new readings per request from 20 fresh agent sessions. The
writers agreed on 686 changes and 113 declines. There was one disagreement. Like
the earlier writers, they used the same underlying model. Their judgments may
have common biases.

Read down the table, taking each candidate's **first** applicable row. The pool
columns give counts of available statements to turn into questions and the
reverse. Each group supplied 80 of each except Across, where we took all 22
questions and 138 statements. In the last three columns both numbers refer to
the same requests among the 160, comparing the two named methods left to right.

| Condition and comparison                     | Ask pool | Tell pool | Agreed |  Letters | With spaces |
| -------------------------------------------- | -------: | --------: | -----: | -------: | ----------: |
| Additional revision, Across → Nested         |      989 |       149 |    159 | 97 → 139 |      0 → 71 |
| Moved or removed boundary, Extend → Across   |    7,524 |        22 |    156 | 67 → 104 |      2 → 52 |
| Different cuts, adjacency alone → Extend     |    6,082 |       881 |     92 |  23 → 72 |      4 → 30 |
| Both agree on a new cut, initial → Extend    |   13,242 |     1,890 |    159 |  1 → 134 |      0 → 82 |
| Both leave the input alone, initial → Extend |  101,074 |    10,815 |    120 |  81 → 85 |     31 → 33 |

- Nested gained 49 and lost 7. **All 49 gains were in telling** (28 → 77). All
  seven losses in asking (69 → 62) began with the same name, from the same
  author. For example, in
  [Amastan's statement](https://tatoeba.org/en/sentences/show/11602654),
  `will iam` became `will i am`. Both smaller forms can move. That tells us too
  little about which reading of the whole is appropriate here. Frequent first
  units in Nested got 69 and 59 in the two directions.
- Across gained 43 and lost 6. Of 39 gains in asking, 20 began with Ziri and 15
  with Sami. For Extend against adjacency alone the changes were +53 and −4,
  including 32 gains beginning with `i`. Frequent first units got 55 of those 92
  cases against Extend's 72. When the cuts agreed on a change, adjacency alone
  also got 134, and frequent units got 137.
- **Most inputs were unchanged.** The last row accounts for 111,889 of 142,668
  eligible groups. On the 78 agreed requests to ask, initial got 44 letter
  strings, Extend 47 and supplied spaces 52. In telling the corresponding counts
  were 37, 38 and 40 of 42. All four gains came solely from changes elsewhere in
  training. Changing just the leading insertion gained two. Extend and initial
  each attempted 118 agreed changes and two of the 40 declines.
  [Full counts](scores.tsv) include all 26 procedures here and in every group.

The large gains in some rows of this table give a misleading impression if added
together. As an exploratory check after scoring,
[weight each direction and condition](weighted.tsv) by available rows divided by
sampled rows, then divide weighted correct changes by weighted agreements. For
questions, the estimated share of correct letter strings rises from 48.8% to
62.6% with Extend and 64.0% with Nested. For statements it rises from 63.8% to
88.8% and 89.9%. The respective estimates with spaces are 14.2%, 21.7%, 24.0%
and 29.2%, 44.5%, 45.6%. They describe the remaining component pool only. A
single sampled row in the largest group represents about 1,263 statements. Small
differences in these estimates have little weight as evidence.

## Where do those changes travel?

We also used the existing readings for the
[transfer sample](../questions/transfer-plan.md) and the
[deliberately challenging Tatoeba sample](../questions/position-plan.md). Here
are complete correct letter strings.

| Source and direction      | Agreed | Initial | Extend | Nested | Given spaces |
| ------------------------- | -----: | ------: | -----: | -----: | -----------: |
| Brown, ask                |     87 |      40 |     47 |     48 |           54 |
| Brown, tell               |     31 |       8 |     10 |     11 |           13 |
| Books, ask                |     99 |      51 |     61 |     61 |           69 |
| Books, tell               |     22 |      12 |     14 |     14 |           16 |
| Joined first words, ask   |    227 |      29 |     29 |     28 |           37 |
| Unfamiliar openings, tell |    224 |     133 |    133 |    128 |          146 |

The last two results are particularly limiting. A change like `she is` to
`she's` leaves less of the mover in the letters, and stripping the apostrophe
conceals the place to look. Even supplying the spaces leaves most of those
questions wrong. We also need better evidence about the position a mover returns
to after an unfamiliar beginning.

[Follow-up on shorter forms](shorter/README.md) ·
[Back to letter divisions](README.md) · [Methods and replay](methods.md)
