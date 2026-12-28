# Audit a comparison benchmark

Which test labels can a model recover from the training answers by transitivity
alone? Use `audit.py` to report separate scores on repeated questions, new
questions with proofs, contradictions and unresolved comparisons. The program
uses Python 3.12+ and its standard library.

## Check training and test data

Start with two UTF-8 CSV files. For example, put these rows in `train.csv`.

```csv
anchor,left,right,answer
B,A,C,left
C,B,A,left
```

Put a model's predictions in `test.csv`.

```csv
anchor,left,right,answer,prediction
A,C,B,right,left
A,B,D,left,left
```

Use the exact headers shown. The optional last column can appear in either file.
Each row needs three distinct IDs. Use `left`, `right` or `equal` for the answer
and prediction. An empty prediction skips scoring that row. A tie must mean
actual equality. Keep IDs stable across files and use separate prefixes for
people and products.

From the repository root, run

```sh
python3 ai/inference/tools/audit/audit.py check train.csv test.csv --proofs proofs.jsonl
```

The example scores 1/2 overall. Training records 1 and 2 imply $AB < BC < AC$,
so the model missed the one deducible answer. The other label remains unresolved
and the model got it right. The JSON summary gives counts, numbers scored,
numbers correct, and accuracy on scored rows in each group. Accuracy is null if
there are no predictions. The optional JSONL output lists the test record,
category, inferred answer and a shortest chain of training records. Record
numbers start at one after the header.

- **direct** means a matching training observation, including reversed choices.
- **deducible** means a matching answer proved with two or more observations.
- **contradictory** means the training evidence forces a different answer.
- **unresolved** means at least two answers remain possible.

The index never learns from test rows. Each test label is checked against
training alone. A contradiction among training answers aborts the check and
reports records forming a conflicting cycle. For noisy surveys, investigate the
respondent, criterion and time period before interpreting any deduction.

By default the index treats $AB$ and $BA$ as the same quantity, as in
[Inference from Similarity](../../../inference.md). Use `check --local` for
independent preferences by user or query. Both modes assume each ranking is
transitive. The index merges ties for cycle detection and searches the original
graph by breadth first search for each proof. A topological order rules out one
direction of search. Only a path can settle a comparison. On large connected
graphs each search can visit all observed edges.

## Test on new entities

```sh
python3 ai/inference/tools/audit/audit.py split all.csv known.csv cold.csv --holdout D
```

This puts every row mentioning D into the test file. Repeat `--holdout` to
choose multiple IDs. Add `--disjoint` to keep only test rows with all three IDs
held out. That mode drops mixed rows and reports how many were dropped. Output
paths must be new. Select held-out IDs before training and fit the model again
on the new training file before computing scores.

## What does the audit add?

[The benchmark](benchmark.py) draws five random strict rankings of pairwise
differences among 24 entities. It assigns each question to training with
probability 0.25 and puts the rest in test. Each question occurs once per
universe. We ran the repository's existing
[Closure](../../heuristic/examples/similarity.py) both per anchor and across all
anchors.

| Method                                     | Answers recovered out of 22,799 |
| ------------------------------------------ | ------------------------------: |
| Exact question match, allowing reversal    |                               0 |
| Transitive closure separately per anchor   |                  10,075 (44.2%) |
| Transitive closure with shared differences |                  11,847 (52.0%) |
| Audit with record-level proofs             |                  11,847 (52.0%) |

Sharing differences recovered 1,772 additional answers on this synthetic
benchmark. The audit agreed with global closure on every question and the
benchmark replayed every proof against the training records. The audit adds
proofs and score breakdowns to the same inference rule. Deducibility shows an
available route to a correct answer. It cannot tell us whether the model used
that route, or whether the split is inappropriate for the intended task.

```sh
python3 -m ai.inference.tools.audit.benchmark
python3 -m unittest ai.inference.tools.audit.test_audit
```

See the [evaluation on 5,000 human rankings](../../experiments/validation) for
results on the SUSHI preference survey.
