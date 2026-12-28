# Ask fewer ranking questions

Use this when each comparison costs human attention and you want a complete,
consistent ranking. The assistant reads any judgments you have, asks a question
that is still open, and saves each new answer. It only fills in comparisons that
follow from the judgments.

## Try it

From the repository root with Python 3.12 or later, use one candidate ID per
line. For example, rank four proposals by urgency.

```sh
printf '%s\n' 'fix login' 'improve search' 'update docs' 'add export' > items.txt
python3 -m ai.inference.tools.labeler.assistant items.txt labels.csv --anchor urgency
```

Enter **l** for left, **r** for right or **e** for an exact tie. Enter **q** to
pause, then run the same command to resume. To correct a mistake, pause, edit or
remove its row in the CSV, and restart. The assistant reports the line of a
contradictory judgment. Use one writer per file.

Add `--next` to preview one question as JSON without writing anything. Once
complete, either invocation prints the final rankings as JSON. Each group is one
rank, with the most preferred group first. Prompts go to standard error.

The labels file can already contain observations. Keep the exact header and use
UTF-8.

```csv
anchor,left,right,answer
urgency,fix login,improve search,left
urgency,add export,improve search,equal
```

These two observations already establish that fixing login outranks adding
export. Use a separate file per criterion or judge. Each ranking must be
transitive, with ties denoting interchangeable positions. If a person is unsure,
pause instead of recording a tie. A wrong answer can propagate, and the
assistant can't detect mistakes that preserve consistency.

For **symmetric similarity**, omit `--anchor`. Every item then serves as an
anchor in turn. Choose whichever candidate is closer to it. This mode shares
information across rankings and assumes one ordering of all unordered pair
distances. Use it only when that assumption makes sense.

## Python API

```python
from ai.inference.tools.labeler.assistant import Assistant

session = Assistant(["a", "b", "c"], anchor="quality")
session.add("quality", "b", "c", "equal")
question = session.next_question()
if question is not None:
    session.add(*question, "left")
print(session.rankings())
```

`infer(anchor, left, right)` returns `"left"`, `"right"`, `"equal"`, or `None`.
`add` rejects contradictions without altering earlier answers. `next_question()`
returns `None` exactly when all rankings are known. `rankings()` raises
`ValueError` if called earlier.

## What did it save?

The [benchmark](benchmark.py) runs Python's built-in `sorted` with `cmp_to_key`
on the same input as the assistant. Both policies consult the **same transitive
closure** before asking, including across anchors. Both receive identical prior
observations. Each run checks every group and its order against the source data.
The table counts mean **additional** judgments on random strict rankings or
independent draws from five equally likely levels. We tried score variants on
seed 42 and evaluated the selected policy on seed 20261227.

| Task                    | Prior | Trials | sorted | Assistant | Assistant wins / losses |
| ----------------------- | ----: | -----: | -----: | --------: | ----------------------: |
| 10 items, strict        |     0 |  1,000 |  22.43 |     22.15 |               448 / 297 |
| 10 items, strict        |    12 |  1,000 |  13.25 |     12.09 |               641 / 193 |
| 32 items, strict        |     0 |    500 | 119.44 |    120.09 |               174 / 265 |
| 32 items, strict        |    64 |    500 |  81.66 |     73.51 |                456 / 34 |
| 32 items, five levels   |    64 |    500 |  23.65 |     21.31 |                360 / 87 |
| 12 anchors, strict      |     0 |    200 | 264.36 |    235.12 |                 199 / 1 |
| 12 anchors, five levels |     0 |    200 | 146.77 |    136.78 |                169 / 28 |

The assistant saved about 10% of the remaining labels on the partially ranked
32-item tasks. With no prior knowledge and 32 strict ranks, `sorted` used
slightly fewer labels. The assistant also spent more CPU time. For example, the
strict 12-anchor trials took about 7.0 ms per run versus 0.68 ms with `sorted`
on one Ryzen 9950X CPU with Python 3.14. These runs simulate consistent answers.
They don't measure actual annotation time or accuracy.

```sh
python3 -m ai.inference.tools.labeler.benchmark
python3 -m unittest ai.inference.tools.labeler.test_assistant
```

## How it works

The [assistant](assistant.py) reuses the repository's
[closure](../../heuristic/examples/similarity.py). For each candidate distance,
count its known successors and predecessors, including itself and its ties in
both counts. The score is their difference divided by the square root of their
sum. The normalization moderates the influence of candidates with many
observations. This is a variant of [Closest Rank](../../heuristic/README.md).

Sort by descending score within each ranking and choose the closest unresolved
neighbors, preferring smaller combined counts when gaps tie. The score increases
with the successor count and decreases with the predecessor count, so it
respects every known strict order. If all neighbors are resolved, transitivity
settles every pair. Scores only guide question selection. Proofs come from the
closure.

Use modest lists. The closure uses quadratic space in the number of candidates
for one ranking and quartic space in the number of entities in all-anchor mode.
Scores and neighbor lists are recomputed for each question.

See the [evaluation on 5,000 human rankings](../../experiments/validation) for
results on the SUSHI preference survey.
