# How much did each observation contribute?

[The main report](README.md) gives the task, examples and limitations. The
[development record](design.md) fixes the comparison. All tables below use test
questions. Counts refer to exact endings unless indicated otherwise.

| Rule                                         |    Direct | Indirect | Direct new | Indirect new |
| -------------------------------------------- | --------: | -------: | ---------: | -----------: |
| Questions                                    |     1,251 |    1,407 |        293 |          602 |
| `copy` at same cut                           |       290 |      403 |          0 |            0 |
| `shift` to best literal overlap              |       485 |      506 |          0 |            0 |
| `mass` by spelling                           |       886 |      441 |        149 |           34 |
| `uses` of proposed form                      |       830 |      606 |         47 |           22 |
| `count` shared frames                        |       918 |      642 |        128 |           53 |
| `near` shared frames between these neighbors |       968 |      655 |        159 |           59 |
| `coverage` first, including optional changes |       977 |  **680** |    **164** |       **79** |
| `required` both forms nonempty               |       975 |      665 |    **164** |       **79** |
| `once` single change                         |       968 |      662 |        162 |           71 |
| `align` up to three changes                  |       969 |      666 |        162 |           72 |
| `arbitrary` shortest movement                |     1,012 |      646 |        160 |           72 |
| `width` one Collection moves same distance   | **1,029** |      654 |        161 |           72 |
| `exact` same two Collections anywhere        |     1,027 |      670 |        162 |           72 |
| `position` same two at same offset           |     1,027 |      669 |        162 |           72 |
| **`start` same two at Start**                | **1,021** |  **668** |    **162** |       **72** |

Here “new” requires a lexical Mass absent from the whole input in every target
ending. In these cases `start` beat spelling on 19 direct and 50 indirect
questions where the reverse happened on six and 12. Without apostrophes anywhere
the corresponding counts were seven to zero and 32 to five. Coverage alone
outperformed the chosen rule on the indirect questions. The second or third
change made little difference at this width. The selected `align` path used
several changes for six direct and 40 indirect questions.

- For `shift` try source cuts through three tokens beyond the given width.
  Maximize the length of the common suffix ending at that cut and at the end of
  the given prefix, then minimize the difference in cuts. Take the earlier in
  remaining ties.
- For `mass` break the witnessed pairs apart. Try any exchange at the first
  disagreement among the same 21,542 forms. Keep the distinct first and last
  tokens requirement. Require that this change plus the remaining source give
  the visible beginning. Prefer the highest
  [ordered character agreement](../measure.py), then more occurrences of the
  proposed form, then lexically greatest ending. This tests one exchange and has
  access to the learned inventory.
- For the [shared paths](run.py), `uses`, `count`, `near`, `coverage` and
  `align` choose among identical offers. `uses` prefers the largest number of
  appearances, breaking ties by shared count. `count` breaks ties by coverage,
  `coverage` by count. `near` starts with local witnesses, then uses coverage
  and count. Each comparison takes the smallest value over a path. `align`
  follows `near` if any path uses an empty interval, otherwise `coverage`.
  `once` uses that same priority and restricts the alternatives to one change.
  `required` uses coverage among nonempty exchanges.
- Optional intervals must have three removal observations in all and at least
  one with the two neighbors at this step. An insertion must be visible, a
  deletion must rejoin the supplied words. For coverage use the global number of
  removals and counts of both forms, counting the empty form at every
  [token boundary](exposure.py), including Start and End. There were 16,267,670
  such positions.
- All [movement rules](movement.py) fall back to `align`. We found 9,371
  adjacent exchanges in the shortest changed intervals of distinct training row
  pairs, 4,660 combinations of Collections and offset. Try a movement at the
  first disagreement that agrees with the entire visible prefix. Prefer the
  largest count for either moving member at that distance (`width`), both
  members anywhere (`exact`), both at this offset (`position`), or both at Start
  (`start`). Require a positive count. `arbitrary` uses only combined width,
  shortest first. On the 87 direct questions with identical Masses in different
  order, `align` matched none, `start` 52, `width` 65. Movement at Start
  accounted for 52 net gains across all direct questions and two across
  indirect.

## Shorter and longer prefixes

| Given words | Panel    | Questions | Shift | Spelling | Align | Same pair anywhere | Start |
| ----------: | -------- | --------: | ----: | -------: | ----: | -----------------: | ----: |
|           1 | Direct   |       771 |    56 |      335 |   523 |                577 |   577 |
|           1 | Indirect |       857 |   176 |      159 |   337 |                340 |   340 |
|           2 | Direct   |     1,251 |   485 |      886 |   969 |              1,027 | 1,021 |
|           2 | Indirect |     1,407 |   506 |      441 |   666 |                670 |   668 |
|           3 | Direct   |     4,716 | 2,538 |    1,043 | 4,302 |              3,841 | 4,349 |
|           3 | Indirect |     1,823 |   881 |      747 | 1,029 |              1,027 | 1,029 |

The qualifying populations change with the prefix. With three visible words,
allowing the same pair to move anywhere spoils many direct answers. At this
width many questions instead require an insertion or deletion. Restricting the
rule to nonempty changes gave just 1,374 direct successes.

## Is the first utterance needed?

Count the very next token, including punctuation, after two given words. The
position-only comparison takes the single most common next token after that
exact beginning at Start in training. Ties keep the first encountered. Empty
evidence gives no credit.

| Panel                       | Questions | Beginning alone | Shift | Spelling | Start |
| --------------------------- | --------: | --------------: | ----: | -------: | ----: |
| Direct                      |     1,251 |             406 |   612 |    1,022 | 1,127 |
| Direct, first must be new   |       228 |              98 |     0 |      157 |   170 |
| Indirect                    |     1,407 |             382 |   728 |      684 |   962 |
| Indirect, first must be new |       342 |              87 |     0 |       53 |    92 |

The last row is close. A large overall advantage need not persist when the next
word itself must be supplied. Where three or more tokens remained, the first
three were all correct on 1,016/1,215 direct and 719/1,337 indirect questions.
Among questions requiring any new Mass and with **no** reference first token
seen after that beginning in training, entire endings were correct on only 1/32
direct and 3/121 indirect questions.

For the same visible beginning and different source utterances, require one
unambiguous first reference token per question and different tokens across the
pair. The writer cannot get both if it gives a single answer for that beginning.
“Crossed” means each first token was right for the other source.

| Pairs                       | Count | Both first | Crossed | Identical first | Both whole |
| --------------------------- | ----: | ---------: | ------: | --------------: | ---------: |
| Direct                      |   317 |        284 |       0 |               5 |        257 |
| Direct, first must be new   |    14 |          8 |       0 |               1 |          6 |
| Indirect                    |   233 |        112 |       1 |               8 |         61 |
| Indirect, first must be new |    46 |          9 |       0 |               2 |          7 |
| Fern                        |    20 |          4 |       0 |               4 |          1 |
| Grace                       |    20 |          1 |       1 |               9 |          0 |

The authored pairs were deliberately difficult and do not estimate performance
on random English. Of 80 next tokens across those pairs, 19 were correct,
including five of the 50 where the first token had to be new. The literal
realignment got 14 and spelling got eight. See [both readings](judgments.tsv)
for how often a different answer was still acceptable.

## Reproduce

Use Python 3.12 or newer from the repository root with the
[fixed English export](../../corpus/tatoeba.md). The first three steps prepare
the exclusions and shared tables. Omit them if those outputs already exist. Keep
`REPHRASE_TRAIN` unset.

```sh
python3 -m ai.training.linked.questions test 0 1 2 3 4
python3 -m ai.training.rephrase.exchanges
python3 -m ai.training.rephrase.optional
python3 -m ai.training.linked.continuation.movement
python3 -m ai.training.linked.continuation.exposure
sha256sum -c ai/training/linked/continuation/training.sha256
sha256sum -c ai/training/linked/continuation/freeze.sha256
python3 -m unittest ai.training.linked.test_continuation
python3 -m ai.training.linked.continuation.panel test
python3 -m ai.training.linked.continuation.study test
python3 -m ai.training.linked.continuation.fresh
sha256sum -c ai/training/linked/continuation/predictions.sha256
python3 -m ai.training.linked.continuation.evaluate test
python3 -m ai.training.linked.continuation.audit test
python3 -m ai.training.linked.continuation.fresh --score
python3 -m ai.training.linked.continuation.review
python3 -m ai.training.linked.continuation.review --score
```

The two review commands recreate the shuffled displays and score the saved
judgments. They do not call an external model. The panel, study and evaluation
commands also accept `dev` after running
`python3 -m ai.training.linked.questions dev`. Files in
`tmp/symbols/linked/continuation/` include separate visible text and IDs, every
ending, witnesses, alternatives and a result line per subgroup.
