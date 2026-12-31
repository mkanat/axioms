# Reproduce the cross-source opening comparison

Use Python 3.14 and GNU C++20 on a little-endian machine. Run commands from the
repository root. The [book procedure](../../books/README.md) prepares the
separate PG-19 paragraph and position files. The Wikipedia
[original transfer](../reproduce.md) supplies its own sealed forecasts,
comparisons and placement files. All the new files below go under
`tmp/symbols/prose/opening/books/`. The programs open the original prepared
inputs read-only.

## Before either full run

```sh
p=ai/training/prose/opening/books
sha256sum -c "$p/design.sha256"
sha256sum -c "$p/freeze.sha256"
python3 -m unittest ai.training.prose.opening.books.test_books
```

[The test](test_books.py) creates its own small books and builds the original
training, selection and voting programs. A Python enumeration tries every legal
width and full start, recording overlapping proposals and distinct physical
positions by set membership. The test requires identical counts in every panel
from [the independent C++ implementation](opportunities.cpp).

For a second small run, use the [prose pilot](../../pilot.py). Prepare its
development [literal](../../literal/) and [exposure](../../overlap/) files
first. This uses the short Wikipedia pilot solely as a check on the programs for
the book study.

```sh
python3 - <<'PY'
from ai.training.prose.opening.books.run import DEST, prepare, score
from ai.training.prose.opening.ledger import PILOT

folder = DEST / "pilot"
prepare(PILOT, folder, "train", "train")
prepare(PILOT, folder, "vote", "dev")
prepare(PILOT, folder, "combine", "dev")
score(PILOT, folder, "dev", wiki=False)
PY
```

## Full runs

All book training and writing use [the original steps](../run.py). `vote` takes
the place of separate `select` and `write` commands at both cutoffs. `combine`
requires the corresponding One forecast ledger. `score` additionally requires
Three and the position exposure screen. It invokes the
[common scorer](../../score.cpp) independently for each supplied method.

```sh
python3 -m ai.training.prose.opening.books.run train train
for s in dev test
do
    python3 -m ai.training.prose.opening.books.run vote "$s"
    python3 -m ai.training.prose.opening.books.run combine "$s"
    python3 -m ai.training.prose.opening.books.run score "$s"
done
```

The additional coverage check on Wikipedia can be run independently after the
earlier procedure has produced `<split>.total`, `<split>.placement` and the
underlying decisions. It never uses the book ballots.

```sh
python3 -m ai.training.prose.opening.books.run wiki dev
python3 -m ai.training.prose.opening.books.run wiki test
```

## Reading the files

`train.txt` reports training counts. The `select` and `write` summaries,
training frames, votes and overrides have
[the original formats](../reproduce.md#reading-the-files). `<split>.total`
counts every forecast including those that keep the fallback. `primary` is the
original whole rule, `literal` and `after` are controlled changes to its vote,
`shift` takes X from one position later, `longer` and `return` require just one
of the two switch conditions, `all` uses every eligible frame and `scaled`
increases the frequency limit. `column` uses the matched literal column
comparison.

`<split>.opportunities` is the post-scoring audit on the books. The
corresponding Wikipedia audit is `wiki.<split>.opportunities`. The command
checks all reference denominators against the shared scorer and, on Wikipedia,
all counts of complete proposals, available repeats at the chosen widths,
correct placements and exact sixes against the
[earlier placement audit](../followup.md). The work on book ballots checks the
counts of supported sites and returning votes against the separate all-eligible
and return-only comparisons.

Each line counts cuts with six ordinary positions remaining. Except for the last
four columns, an opportunity can count again from a nearby cut. A row with a
complete match to training or a shared run of 32 is omitted from the `clear`
panel.

| Field                 | Counted cuts                                                                      |
| --------------------- | --------------------------------------------------------------------------------- |
| `n6`                  | All with six available                                                            |
| `room`                | At least six visible, the minimum length for X and the two flanks                 |
| `letters`             | Enough room and alphabetic first token                                            |
| `legal`               | At least one permitted width and frequency                                        |
| `possible`, `wider`   | Some permitted X repeats in the six, or one of width greater than one does        |
| `frames`, `supported` | Some frame qualifies, or a frame qualifies and some permitted X repeats           |
| `chosen`              | The selected X would fit somewhere in the author's six                            |
| `returns`, `complete` | The winning vote contains a return marker, or can place all of X                  |
| `available`           | A complete proposal has at least one right position in the author's six           |
| `placed`, `exact`     | The proposed position is right, or the whole six including that proposal is right |

The last four columns count distinct target starts **and** widths in each
paragraph. `positions` counts all actual occurrences that were possible from
some qualifying cut. `proposals` counts all complete proposed targets. `right`
counts correctly placed targets. `six` counts those where the **first** full
proposal also got the entire six right.
