# Checks on revising the next Mass

## Earlier writing comparisons

The procedure only changes divisions at query time. We used the
[previous writer](../shorter/README.md) with the same observations and checked
the old and supplied-space controls for every ID. These panels had already been
scored in earlier experiments. Each entry gives exact letters and End, then also
all the spaces. The last column uses the supplied spaces during both training
and writing for the [exchange writer](../../questions/README.md). Its
shorter-form evidence still comes from unspaced training letters. All procedures
lose apostrophes and other internal punctuation. Missed questions count as
failures on agreed targets.

| Requested change              | Agreed |    Previous | Space after writing | Revise first | Supplied spaces |
| ----------------------------- | -----: | ----------: | ------------------: | -----------: | --------------: |
| Development, ask              |     76 |     66 / 37 |             66 / 38 |      66 / 38 |         68 / 68 |
| Development, tell             |     38 |     35 / 16 |             35 / 18 |      35 / 18 |         36 / 36 |
| Original test, ask            |    228 |    164 / 88 |            164 / 88 |     165 / 89 |       186 / 186 |
| Original test, tell           |    126 |    112 / 63 |            112 / 68 |     112 / 68 |       112 / 112 |
| Joined openings, ask          |    227 |    203 / 97 |           203 / 100 |    203 / 100 |       215 / 215 |
| Earlier hard questions, tell  |    224 |    128 / 71 |            128 / 71 |     128 / 71 |       146 / 146 |
| Earlier cut comparisons, ask  |    453 |   342 / 161 |           342 / 162 |    343 / 163 |       390 / 390 |
| Earlier cut comparisons, tell |    233 |   202 / 114 |           202 / 114 |    202 / 114 |       221 / 221 |
| Shorter forms, ask            |  1,572 | 1,268 / 640 |         1,268 / 648 |  1,299 / 661 |   1,381 / 1,381 |
| Brown, ask                    |     87 |     48 / 11 |             48 / 11 |      48 / 11 |         55 / 55 |
| Brown, tell                   |     31 |      11 / 5 |              11 / 5 |       11 / 5 |         13 / 13 |
| Books, ask                    |     99 |     61 / 26 |             61 / 27 |      61 / 27 |         69 / 69 |
| Books, tell                   |     22 |      14 / 7 |              14 / 7 |       14 / 7 |         16 / 16 |

On the shorter forms, keeping the first H while applying the same cuts gave
1,297 / 660. In the earlier cut comparisons one statement gained all the spaces
and one lost them. None of these comparisons support a general improvement in
writing outside Tatoeba. On the original test the revised method offered 240
questions and 128 statements. It offered 11 questions and one statement on joint
declines and missed one of the 126 agreed statements.

## New sample and paired differences

[Selection](judge.py) starts from the one representative chosen per connected
component by the [original panel procedure](../../questions/panel.py). We
exclude the previous test requests listed in [sample.py](../sample.py), then the
800 and 1,600 from our two studies. We also exclude all 699 components
containing a source spelling from the previous linked expansion check, 57 of
which were already excluded. Use only period-ending inputs. The [plan](plan.md)
lists the available and drawn counts in priority order. Each representative
falls in exactly one group and receives weight N/n where N were available and n
were drawn. Eligibility uses the supplied English words, and group assignments
use inferred units only.

The [score file](scores.tsv) reports counts by group, including offers, attempts
on agreed targets and offers on joint declines. The gains and losses compare
against the named `base`. The two groups of rejected proposals use the weaker
alternatives `place_only` and `adjacent`. The final weighted rows always compare
with `old`. Divide estimated successes by estimated agreements to get the
percentages in the [results](README.md). Each percentage depends on the sampled
readers' willingness to convert a statement.

For a check on sampling uncertainty use each request's **paired difference** in
success, assigning zero to unagreed requests for both methods. The estimated
difference in correct counts is the sum of the group means times N. Treat the
fixed digest order like sampling without replacement. The estimated variance of
the difference is the sum of N(N−n) times the within-group sample variance of
the paired differences divided by n. We report the resulting standard errors on
counts. These omit any uncertainty about the corpus, reader agreement, procedure
selection and transfer to other contexts.

| Compared with revising first           | Additional correct letters ± standard error | Additional complete answers ± standard error |
| -------------------------------------- | ------------------------------------------: | -------------------------------------------: |
| Previous writer                        |                                   +213 ± 29 |                                    +802 ± 62 |
| Space after writing                    |                                   +213 ± 29 |                                    +118 ± 21 |
| Split by occurrence increase only      |                                   −124 ± 56 |                                     +68 ± 85 |
| Split by adjacency and sufficient uses |                                    −87 ± 63 |                                 +1,202 ± 154 |

Positive differences favor revising first. Several alternatives gained a similar
number of complete answers. We cannot distinguish a clear best rule here.

## Repeat the experiment

Run [the earlier steps](../shorter/replay.md) first. From the repository root
with Python 3.12 or later, use

```sh
m=ai.training.movement_letters.compete
d=tmp/symbols/movement_letters/compete
python3 -m "$m.reconsider"
python3 -m "$m.judge"
sha256sum --quiet -c ai/training/movement_letters/compete/decisions.sha256
python3 -m "$m.write" --panels dev test fresh transfer separate short compete
python3 -m "$m.measure" dev
python3 -m "$m.measure" test
python3 -m "$m.score" dev test fresh transfer separate short compete
python3 -m "$m.audit" | tee "$d/audit.log"
python3 -m unittest ai.training.movement_letters.compete.test_compete
sha256sum --quiet -c ai/training/movement_letters/compete/results.sha256
```

Try the [examples](README.md) locally.

```sh
python3 -m ai.training.movement_letters.compete.write --prompts 'shehasaheartofgold.' 'itsmellsliketom.' 'itsawholenewballgame.' 'theyhavenobodytoadvisethem.'
```

We fixed the [decision checksums](decisions.sha256) covering the five main
scripts, plan, training counts, sample and 12 reading sheets before collecting
the new answers. We updated the digest for `measure.py` after Ruff changed the
layout of a list. Its earlier digest was
`a4f3ea199059f3031a611af0b756ed08928addf4de55310af8ab7f041e94f436`. The Python
syntax trees matched, and rerunning both splits reproduced the boundary tables
byte for byte.

[Results](results.sha256) cover the observations, proposed changes, scores and
audits. Regenerating the first 23 files through boundary scoring with Python
3.12 and a different hash seed gave byte-identical files to Python 3.14 in 37
seconds on one core with peak resident memory of 544 MiB. The separate writing
score and audit replays matched. A reviewer reconstructed the training counts,
192 boundary records, all 86,400 writing outputs or abstentions and 378 score
rows, using the earlier observation files for the writer. This checks
implementation and scoring. It cannot establish the correctness of the
judgments.

- [reconsider.py](reconsider.py) builds the shared tables.
  [measure.py](measure.py) makes [development](dev-boundaries.tsv) and
  [test](test-boundaries.tsv) tables. `right` gives the net change in correct
  word intervals. `changed_h` counts changes to the earlier H after a split. The
  `held` rows have a possible short form left intact by the old writer.
- [judge.py](judge.py) writes the mixed request sheets under `readers/`.
  [writers.tsv](writers.tsv) has IDs and digests in the
  [same format as before](../shorter/replay.md). To conduct a new reading in a
  separate checkout, supply two 80-line answers for every sheet under the
  [same instructions](../../questions/guidelines.txt) with `-a` and `-b`
  appended before the extension. Run the `judge` module with `--collect`. The
  recorded digests suffice for normal replay.
- [write.py](write.py) generates all proposals without access to the answer
  digests. [score.py](score.py) checks IDs, letters, directions, agreement and
  controls and writes [scores.tsv](scores.tsv).
- [audit.py](audit.py) contains post-scoring checks, including the
  [68 training matches](seen.tsv). These record a request ID, whether it was the
  prompt (`.`) or answer (`?`), byte offset starting at zero and byte count in
  lowercased `train.letters`. We look for a substring of one row, omitting End.
  Normal replay checks every exclusion by the input or answer digest. To repeat
  the search for any further matches, one needs the original local readings.
  Running the `audit` module with `--private` on those regenerates `seen.tsv`
  under the temporary directory.
- The audit also inspects the restriction on U omitted in the plan text. There
  were 176 otherwise eligible test rows with U absent from training and no prior
  revision. Restoring the omitted pairs would enable 25 more adjacency proposals
  and eight additional primary splits. Six cuts would be correct, gaining eleven
  exact word intervals, two exact rows and losing no exact rows. A reviewer
  found 14 of the 126,229 eligible inputs would switch groups, replacing two
  selections in a new draw. No input actually drawn would change group or
  primary answer.

## Key to procedures

| Labels                                | Difference from previous writer                                                                                                     |
| ------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| `old`, `given`                        | [Guard](../shorter/README.md) on statements and [Nested](../README.md) on questions, or the supplied-space control described above. |
| `mass_only`, `place_only`, `together` | Move X using frequency alone, position alone or both.                                                                               |
| `single`, `unpaired`                  | Try moving X before just one unit, or substitute absence of a paired U for the frequency check.                                     |
| `adjacent`, `seen`                    | Require adjacent parts each at least as frequent as U, or also require V at +1 after H.                                             |
| `variety`, `total`, `both`            | Add requirements on V at +1 for increases in different openings A, occurrences or both.                                             |
| `column`, `common`, `pooled`          | Require both increases and W at +2 for this H, for the most common H (`is`) or for all H pooled.                                    |
| `again`, `fixed`                      | Try `together` then `column` if no reassignment. Choose H again where possible, or keep the first H.                                |
| `output`                              | Write with `old` and add just the new space from `again` if the entire tail beginning at U survives.                                |

[Results](README.md) · [Back to the first experiment](../README.md)
