# Snapshot inputs

From the axioms repository root, run the [generator](inputs.py) with the
[Space AI word record](https://github.com/mkanat/space-ai/blob/f2d6e7a/space/words.csv)
and an output directory for about 394 MB of test data.

```sh
.venv/bin/python -m ai.inference.experiments.algorithms.compiler.snapshot.inputs \
  "$HOME/projects/space-ai/space/words.csv" tmp/compile-study/snapshot
```

Each input has a decision CSV and a separate query TSV. The CSV uses the Space
AI header and spelling conventions. The generator verifies the digest of the
source record. The TSV contains one subject, two alternatives and one decimal
answer mask per line, without a header. Labels omit the optional `[1]` suffix.
Masks 1, 2 and 4 mean first preference, equality and second preference
respectively. Mask 7 means all three answers are possible.

| Input     |  Entities | Decisions | Observed pairs | Groups after ties | Distinct strict arrows |
| --------- | --------: | --------: | -------------: | ----------------: | ---------------------: |
| words     |     6,119 |    34,691 |         30,206 |            27,161 |                 31,646 |
| copies    | 1,003,516 | 5,689,324 |      4,953,784 |         4,454,404 |              5,189,944 |
| connected | 1,060,864 | 4,747,262 |      3,149,823 |         2,887,679 |              4,485,118 |

## Word inputs

`words.csv` is the original file. `copies.csv` gives each of 164 copies a
separate label prefix. The copies preserve the graph structure and path lengths
within the original data.

The generator takes 2,000 samples of each of six kinds of questions. Four kinds
are recorded preferences, recorded ties, preferences implied by two decisions
and ties implied by two decisions. The latter two exclude recorded questions.
The other two kinds compare observed pairs with no path in either direction or
compare an observed pair with an unseen pair. For `copies`, each question goes
to a uniformly chosen copy. Queries across the batch touch all 164 copies. Each
question stays inside one copy.

## Connected input

In each of 4,096 blocks, three subjects A, B and C compare 256 alternatives. For
A, 224 alternatives form a 14 by 16 grid. The distance increases by a strict
arrow with every step right or down. The other 32 alternatives tie the first 32.
B uses the same construction with the alternatives rotated by 223 positions. C
ranks all 256 in one chain starting at position 190.

One alternative is both the last grid cell for A and the first for B. Its
preference for A over B links those distances. A second such link connects B to
C. To connect consecutive blocks, insert the distance between C and the next A
between the last distance of the chain and the first distance of the next grid.
At every sixteenth boundary, direct both arrows into that new distance. This
keeps all groups in one weakly connected graph while limiting how far a search
can travel. The graph is acyclic after merging ties.

The 12,000 questions include 2,000 of each kind below.

- A tie between a grid cell and its alias.
- Two incomparable cells in opposite corners of a unit square.
- One observed and one unseen pair.
- A comparison across both joins, with a shared alternative as the subject.
- A long comparison in the chain.
- A comparison between the top and bottom grid rows, potentially incomparable.

Each question visits a randomly chosen block. A directed path that leaves a
block cannot re-enter it, so the answers computed within one block are exact for
the whole graph. No question asks about an inter-block connector. This workload
tests a large connected index with local queries and regular structure. It does
not establish latency for arbitrary long searches.

## Answer checks

The generator shuffles queries and randomizes the order of alternatives using
seed 872014. Some questions repeat. The independent
[Python graph search](../../chains.py) checks both directions and retains ties
as two arrows. Counts for these fixed batches are below.

| Input     | First |   Tie | Second | All three |
| --------- | ----: | ----: | -----: | --------: |
| words     | 2,001 | 4,000 |  1,999 |     4,000 |
| copies    | 2,001 | 4,000 |  1,999 |     4,000 |
| connected | 2,445 | 2,000 |  2,540 |     5,015 |
