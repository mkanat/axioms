# Independent reconstruction of the writer

[The writing experiment](../plan.md#writing-an-altered-expression) asks which
occupant might take X's place given four exterior Masses. [replay.py](replay.py)
reconstructs the decisions of [write.cpp](../write.cpp) in Python using only the
numeric questions and four observation files. The original forecasts are opened
in a separate comparison step after the replay has been saved.

- Count pages straight from `edits` for X as the old occupant, the new occupant
  or either. Count each page once, even if several occurrences there tie for the
  best alignment. Recount the distinct pages attaining the best agreement under
  each position rule separately.
- Index `samples` by position and Mass, using `ranges` for the sampled rows and
  ordinary page counts. Count how many of the four query positions match each
  sample row and how many have a match anywhere. An unknown exterior Mass (ID
  zero) never counts. Under the unsigned control take a multiset intersection.
- Take the already derived intermediary counts from `pathways`. Read the
  directed chain count from the queried endpoint. A direct decision by `aligned`
  takes priority over an indirect `joint` fallback. The latter needs a unique
  winner with two or more intermediaries.
- Abstain on tied or unsupported choices except in the equal-coverage
  comparisons. Break remaining ties there by the earliest exchange line
  permitted in that direction, or the smaller candidate ID for indirect choices.

This checks the output passed to [review.py](../review.py). It assumes the
observations, intermediary counts and visible questions supplied to both
implementations. It does not check the original paragraph alignment, hidden
answers, external labels or downstream scoring.

## Pilot

All **6,348 queries × 38 fields** matched, including 33 choices per query. Both
full reply files have SHA-256
`f78a0a3f5b0175cec4ef832ae9bebd7c6fa276d467e49ef292bb7524e1be669f`. The
4,096-query sample also matched. Coverage differed when tied choices were
withheld. Counts below measure decisions, without reference to correctness.

| Two rules                           | First issued | Second issued | Only first | Only second | Different when both issued |
| ----------------------------------- | -----------: | ------------: | ---------: | ----------: | -------------------------: |
| `both` and `together`               |        2,953 |         3,128 |         76 |         251 |                        573 |
| `common` and `ranked`               |        3,571 |         3,571 |          0 |           0 |                        828 |
| `forward` and `aligned`             |        2,659 |         2,833 |         61 |         235 |                        385 |
| `forward_first` and `aligned_first` |        3,238 |         3,238 |          0 |           0 |                        620 |
| `bridge` and `joint`                |          995 |         1,206 |        204 |         415 |                        244 |
| `bridge_first` and `joint_first`    |        1,957 |         1,957 |          0 |           0 |                        966 |

## Full training observations

Both programs used the same 2,447,347 exchange occurrences, 792,025 indirect
pairs and 21,098,294 sampled ordinary uses. The replay checks 4,096 questions
per released split with the selection rule given below.

| Split       | Questions | Checked | Fields checked | Differences |
| ----------- | --------: | ------: | -------------: | ----------: |
| Development |    25,324 |   4,096 |        155,648 |           0 |

The development replay had SHA-256
`f9c7257fd772167f98d5d2d5e63b94ee0213a1a12bfb703f5713e4161ac5415c`. Of the 3,490
sampled questions with direct evidence, 68 had it only in the opposite
direction. On those 3,490 questions, `ranked` changed 1,173 of the `common`
choices. On the 2,924 with an indirect option, `joint_first` changed 2,221 of
the `bridge_first` choices. Both comparisons preserved coverage on every
request.

## Run from the repository root

```bash
v=ai/training/revisions/meaning/verify
python3 -m unittest "$v/test_replay.py"
python3 "$v/replay.py" issue pilot
python3 "$v/replay.py" compare pilot
```

For each subsequent split, check **4,096** questions against the full training
observations. Select the smallest SHA-256 values of ASCII
`writer-v1/{split}/{i}` with zero-based decimal question number `i` and no line
ending. Restore request order for comparison. These samples check agreement
between programs. They do not determine which rows count in the experiment.

After release of a split, run the corresponding pair of commands.

```bash
python3 "$v/replay.py" issue dev --sample 4096
python3 "$v/replay.py" compare dev --sample 4096
python3 "$v/replay.py" issue test --sample 4096
python3 "$v/replay.py" compare test --sample 4096
```
