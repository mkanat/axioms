# Independent check of the [joint positions experiment](../plan.md)

This is a check on the measurements. It adds no prediction rule. Start in the
repository root, with the [prose files](../../../files.md) and the saved
`frames`, `options`, `evidence`, `choices` and `report` for the desired
partition. All Python code uses only the standard library. The sampled recount
also needs a C++20 compiler named `g++` and a little-endian host.

## Rehearsal

```bash
python3 -m unittest discover -s ai/training/prose/joint/shapes/check
python3 -m ai.training.prose.joint.shapes.check.replay
python3 -m ai.training.prose.joint.shapes.check.sample pilot
python3 -m ai.training.prose.joint.shapes.check.scores pilot
```

[The complete replay](replay.py) starts from the pilot paragraphs and article
IDs. It case-folds the words and assigns numbers in first appearance order.
[The opening check](openings.py) groups training positions by their final one or
two words, then extends each match directly. It reconstructs One, Three, Short
and all tied choices with up to six later columns. It finds shared runs of 32
words and whole paragraphs from the maximum matching widths. This replay
consults the pilot literal and exposure tables only to check the independently
reconstructed decisions. It uses no training index.

[The cell check](cells.py) starts at each possible **answer** in the training
paragraph, including End. It visits the last five positions and every ordered
pair among them. Each pair has a separate coordinate, even if two words are
equal. It derives the displaced and unrestricted counts from these same
observations. It recomputes all 17 decisions with tuple comparisons and positive
column maxima, then scores exact next words and End. Page totals include
offsetting changes on the same page.

The complete replay matched 75,452 openings, 10,771 ties, 36,128 alternatives
including 290 Ends, 1,625,760 count fields and 183,107 decisions. All 12 numeric
fields in all 361 rows of the pilot report agreed. These are checks of the small
rehearsal. None of those scores estimate performance on new writing.

## Full-size check

[The sampled check](sample.py) recomputes all 17 choices from every stored tie.
It also checks that each joint count fits inside both supporting pair counts and
that the sum for two different placements fits inside the unrestricted count. It
uses the following fixed samples for a direct check.

- Take 64 distinct openings from all positions on the selected pages before
  reading the ties. For integers starting at zero, take SHA-256 of the ASCII
  string `shape-openings-v1/{integer}`, interpret as unsigned big-endian and
  reduce modulo the number of positions in the partition. Skip repeats and pages
  outside the experiment. Short openings and ineligible positions stay in the
  sample. This can detect omitted ties.
- Separately, take the 64 smallest SHA-256 values of `shape-check-v1/{request}`
  in each of three sets. Use every tie, every tie containing End, and every tie
  where all proposed answers appear at most 8,192 times each in training. Keep
  each selected request once. The two restricted panels deliberately stress
  boundary and small-count cases.

[The direct scan](recount.cpp) walks the training text once. It never opens the
writer's postings or literal results. [A separate table](origins.hpp) recognizes
endings of lengths one through five and saves the six following positions for
each of the first 256 matches at an ending. A longer list is ineligible.
[The ballot check](origins.py) then reconstructs the tied alternatives in order
and the actual supporting site left after all later columns. The same scan
independently counts every requested relative position and training answer
frequency. The full-size check can see only the last five words of each selected
opening in the target. It does not need the next word.

On the pilot, the four samples yielded 223 distinct positions. The check
verified 58 ineligible openings, 165 ties, 500 proposed answers and their
supporting sites, and all 22,500 count fields. It is possible to miss a rare
fault outside a sample. Only the pilot has a complete independent recount of all
training evidence.

```bash
python3 -m ai.training.prose.joint.shapes.check.sample dev
```

Use `--ranks-only` to check the archived evidence and decisions without the
training text. Use `--sample-only` to rerun just the independent sample. A run
on the test partition requires its separately released forecasts.

## Independent paired scores

After the saved report is complete, run the [scoring check](scores.py). This
step reads author outcomes. It checks all 17 methods on every tie against the
first candidate and against the separate positions. It also checks the first tie
per article, two-way ties, all-alphabetic cases, clear paragraphs and cases with
the answer among the choices. The clear paragraph check uses the saved exposure
flags.

```bash
python3 -m ai.training.prose.joint.shapes.check.scores dev
```

On the pilot these seven comparisons matched all 119 rows. For all openings the
check independently counts pages and turns and verifies every paired change. It
uses the report's count of correct first choices outside ties as a common
baseline. The separate complete replay checks those choices too on the pilot.

## Development checks

The [predeclared source hashes](before.sha256) cover the replay, the direct
sample and the paired scores. On development, every one of the 7,400,253
decisions on 435,309 ties agreed when recomputed from the archived evidence.
Among 1,472,827 alternatives, the scan independently checked 597 in order,
including their surviving sites, frequency and 26,865 fields. The four samples
together covered 252 openings, 193 tied and 59 ineligible. There were 9,932
End-bearing ties and 5,744 meeting the rare-answer condition.

The outcome check verified all 119 paired rows and all 17 changes across
4,334,060 openings on 8,951 pages. On the ties, 91,630 next words were among the
choices, with 57,435 correct by largest joint counts and 56,584 by the same vote
ignoring spacing. See the [full results](../results/dev.tsv). These direct
checks do not independently regenerate the separate literal writers on full
development data.

After seeing those results we also checked arithmetic on all 420 rows, including
the literal controls. The [additional check](algebra.py) verifies that reversing
a comparison exchanges gains with losses and article extrema, that width totals
add up and that counts agree across reference changes. It reads only the report.

```bash
sha256sum --check ai/training/prose/joint/shapes/check/before.sha256
python3 -m ai.training.prose.joint.shapes.check.algebra ai/training/prose/joint/shapes/results/dev.tsv
```
