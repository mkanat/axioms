# Independent reconstruction of the three tables

How can we tell whether the earliest exchange accidentally taught the last one
using the very page we hoped to explain? The [discovery plan](../plan.md)
assigns every row to one of three classes. This Python check records every
subset of those classes which could have supplied each observation. It begins
with only the two [training texts](../../../corpus/simple/plan.md). All
comparisons with the released tables come after the third round.

## A small intervention

The [fixture](test_replay.py) gives three pairs of rows to each class. The rows
shown here are examples. Within a class, at least one immediate neighbor changes
across the three examples.

| Class | Ordinary English         | Simple English             |
| ----- | ------------------------ | -------------------------- |
| A     | a **port** near          | a **harbor** near          |
| B     | the **major** port today | the **large** harbor today |
| C     | a major **project** at   | a large **plan** at        |

On the first pass, the procedure finds `port` ↔ `harbor` and the complete pairs
`major port` ↔ `large harbor` and `major project` ↔ `large plan`. On the second
pass A helps find the smaller `major` ↔ `large` in B. On the third pass B can
teach `project` ↔ `plan` in C.

Now move the C rows into A, changing only the classes. The second discovery
survives. The third disappears. The observations in B depended on A. They cannot
teach A in turn, even when the actual articles in A are different.

## How the check works

- [Find every unique interval](observe.py) of one through three alphabetic
  Masses across the joined rows. Start and End occupy separate positions. Match
  the two immediate neighbors in the literal pass. On later passes find every
  occurrence of each available learned origin, then try intervals on both sides.
  Compare the opposite literal neighbor even if the two intervals or the two
  parts of the origin have different lengths.
- [Recompute support](replay.py) by grouping the observations in a temporary
  SQLite database. The classes A, B and C have values 1, 2 and 4. Each
  observation records a bit at the sum of the class values in each subset that
  could yield it. A literal observation from class A is available in A, AB, AC
  and ABC. For an observation in B which requires teaching from A, only AB and
  ABC remain. If the same placement could instead learn from C, BC also counts.
  Each placement contributes once per paired page.
- Require each class learning an origin to be outside the subset that qualified
  it. Require variation of the two-neighbor context separately on each side of
  the pair. A teaching table needs two articles, the published table three.
  Record publication at first qualification, then continue to record later
  supporting observations separately.
- Check the complete list of published exchanges in order. For every eventually
  published pair, compare **all** supporting article numbers, both zero-based
  token offsets and the round of each first observation. Require each record
  exactly once, allowing the witnesses in any order.

Agreement checks the implementation of these positions and counts. Whether an
inferred pair shares a Meaning is a separate question.

## Reproduce

Run the fixtures from the repository root with Python 3.12 or later. They also
exercise all 162 combinations of origin direction and the four widths.

```sh
python3 -m unittest ai.training.simple.mobility.check.test_replay
```

After preparing `train.en.txt`, `train.simple.txt` and the primary ledgers, run
the complete check.

```sh
python3 -m ai.training.simple.mobility.check.replay
```

The first table counts the new observations of any exchange in that round, the
new published pairs and the distinct teaching pairs available in at least one
class. The second table groups the supporting observations of published pairs by
the round of publication and the round of first observation. The last two lines
give the SHA-256 of the exchange list and the supporting records sorted by
source phrase, target phrase and numeric article order.
