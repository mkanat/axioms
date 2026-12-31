# Repeat the shorter-form experiment

Prepare the [earlier study](../methods.md) first, including the five writing
panels and their saved predictions. Its commands also build the Tatoeba letter
counts. Use Python 3.12 or newer from the repository root.

```sh
m=ai.training.movement_letters.shorter
d=tmp/symbols/movement_letters/shorter
python3 -m "$m.discover"
python3 -m "$m.matrix"
python3 -m "$m.draw"
sha256sum --quiet -c ai/training/movement_letters/shorter/decisions.sha256
python3 -m "$m.propose" --panels dev test fresh transfer separate short
python3 -m "$m.validate" dev | tee "$d/dev-controls.log"
python3 -m "$m.validate" test | tee "$d/validate-test.log"
python3 -m "$m.score" dev test fresh transfer separate short
python3 -m "$m.audit" | tee "$d/audit.log"
python3 -m unittest ai.training.movement_letters.shorter.test_shorter
sha256sum --quiet -c ai/training/movement_letters/shorter/results.sha256
```

Try a few lowercase unspaced statements ending in a period.

```sh
python3 -m ai.training.movement_letters.shorter.propose --prompts 'hesready.' 'hesbeenhere.' 'tomscarisonthelawn.'
```

The [decision checksums](decisions.sha256) cover the plan, primary scripts,
training contrasts, observed positions, ID selections and 20 input sheets before
collecting any new readings. The [results](results.sha256) also cover the
proposed changes, score sheets and audits. We repeated discovery, position
counting, selection, prediction and test link scoring under Python 3.12 with a
different hash seed. All 30 output files matched the Python 3.14 run. This part
took 53 seconds on one core with a peak of 346 MiB RAM. The separate score
replay matched too.

A reviewer independently reconstructed the 12,706 retained contrasts, all
208,794 position counts, development and test boundary and link results, 62,040
proposed changes or abstentions, and all 352 writing score records. This used
the earlier inferred letter divisions and existing writer observations. Neither
the independent checks nor the replay assess whether the judgments themselves
are correct.

## Scripts and references

- [discover.py](discover.py) records the matched letters, final mark of the
  longer form and both input IDs in `pairs.tsv`. [matrix.py](matrix.py) recovers
  U from the initial divisions of the shorter training statement. It reads the
  independent surrounding positions in the **Nested** training divisions. It
  saves those counts in `counts.json`.
- [validate.py](validate.py) checks initial apostrophe recognition and expanded
  statements on the supplied original divisions and links. The `given` **link**
  control uses Guard with the original input spaces. All other link comparisons
  see inferred units only.
- [draw.py](draw.py) excludes earlier components and reproduces the
  [planned sample](plan.md) and its mixed reading sheets under `readers/`.
  [writers.tsv](writers.tsv) contains the ID, SHA-256 digests of the two
  [separate answers](../../questions/guidelines.txt) and, for full agreements,
  the digests of the projected word sequence and unspaced answer. The original
  answer digest preserves token boundaries and folds case. A dash means a
  decline. An asterisk in the last two columns indicates disagreement. The
  original text stays out of the repository. To replace the judgments in a
  separate checkout, save new readings beside each input file with `-a` and `-b`
  appended before the extension, then run the `draw` module with `--collect`.
- [propose.py](propose.py) writes each full answer without reference access.
  [score.py](score.py) checks all IDs, input letters, the unchanged earlier
  comparisons and reference agreement. The [score table](scores.tsv) uses
  [the original definitions](../methods.md), comparing against `compared_to`.
  `short` identifies the new sample. Its weighted rows are estimated counts
  against Nested. [audit.py](audit.py) reports post-scoring checks and the
  underlying training counts for the examples.

## Names in the scores

| Procedure                      | What changes                                                                                                                                |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------- |
| `nested`                       | Keep the earlier writer on all statements.                                                                                                  |
| `raw`, `first`, `edge`, `pool` | Use the most common H per X. Vary how to recognize AX as in [the first table on boundaries](README.md).                                     |
| `same_a`                       | Prefer H with more short-form contrasts at this A.                                                                                          |
| `witness`                      | Prefer H with a short-form contrast at this U.                                                                                              |
| `next`                         | Prefer H witnessed in A H U at Start, ignoring the distinct-position check.                                                                 |
| `matrix`                       | Also require each alternative H to have a majority of distinct U absent from the leading reading.                                           |
| `counts`                       | Among the Matrix candidates prefer the greatest A H U count.                                                                                |
| `adjacent`, `previous`         | Among the same candidates test U immediately after or before H anywhere in the row.                                                         |
| `direct`                       | At selection, remove any H missing from the original exchanges.                                                                             |
| `two`                          | For a tie on U use a second independent column at +2 after H in rows beginning with A H. Include End.                                       |
| `guard`                        | Take Matrix and keep AX intact where both the frequency of AX after movers and the direction of U favor retention.                          |
| `body`, `side`, `opposite`     | Try each check alone or both with the direction reversed.                                                                                   |
| `cuts`                         | Use AX and its new divisions with the old writer, without expanding.                                                                        |
| `kept`                         | Use Guard and, when retaining AX, give the new divisions to the old writer.                                                                 |
| `given`, `given_guard`         | In **writing**, use original divisions in the earlier writer alone or also use Guard on the original input units. Neither gets apostrophes. |

[Results](checks.md) · [Back to the initial experiment](../README.md)
