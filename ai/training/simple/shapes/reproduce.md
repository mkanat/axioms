# Reproducing the boundary experiments

Work from the repository root. The
[paired corpus](../../corpus/simple/README.md) describes how to prepare the
aligned November 2023 English and Simple English introductions, page
assignments, metadata, licenses and overlap screens. The source text,
intermediate observations, answer tables and anonymous presentation packets stay
under `tmp/symbols/simple/`. All commands here use Python 3.12 or later with the
standard library. The accelerated writer also uses `g++` with C++20. Each
command is single-process or runs subprocesses one at a time.

## Inspect or rerun

```sh
d=ai/training/simple/shapes
sha256sum -c "$d/initial.sha256"
sha256sum -c "$d/freeze.sha256"
python3 -m unittest discover -s "$d" -p 'test*.py'
python3 -m ai.training.simple.shapes.run train
python3 -m ai.training.simple.shapes.demo
```

The tests use invented material. The end-to-end test runs in a fresh directory
with its own tiny synthetic training, calibration and development files. It
checks writing, scoring, both orders of composition, blinded inversion, sampled
replay, panel assignment and results export. The short demonstration uses the
actual training observations and an invented input. Give it a single argument to
try a different normalized statement, pair or triple.

```sh
python3 -m ai.training.simple.shapes.demo \
  "Lorin Vexley is a writer. Vexley wrote three books."
python3 -m ai.training.simple.shapes.demo \
  "Lorin Vexley is a writer. Vexley wrote three books. Vexley was born on 14 May 1982."
```

Run the different phases independently. The issue command in each group writes
all proposals before the comparison procedure runs.

```sh
python3 -m ai.training.simple.shapes.run issue calibrate dev
python3 -m ai.training.simple.shapes.run score calibrate dev
python3 -m ai.training.simple.shapes.replay --matrix calibrate dev
python3 -m ai.training.simple.shapes.panel pilot
python3 -m ai.training.simple.shapes.archive pilot
```

The reserved partitions and independent requests are evaluated with the choices
in the [protocol](protocol.md) fixed.

```sh
python3 -m ai.training.simple.shapes.run issue \
  reserve test different/reserve different/test prompts
python3 -m ai.training.simple.shapes.run score \
  reserve test different/reserve different/test prompts
python3 -m ai.training.simple.shapes.replay \
  reserve test different/reserve different/test prompts
python3 -m ai.training.simple.shapes.archive verify
sha256sum -c ai/training/simple/shapes/results/outputs.sha256
```

The [table exporter](archive.py) keeps the selected, text-free comparisons.
`archive verify` checks their bytes against a fresh export. To examine a row
outside that selection, use the complete tables in
`tmp/symbols/simple/shapes/PART/`. Each partition has a primary `main/`
directory and, for articles, a separate `mirror/` directory. The `certain/`,
`family/`, `echo/` and `composition/` studies each have their own ledgers and
result directories inside the partition.

## From the paper to the individual checks

| Stage                                | Programs and artifacts                                                                                                                                                                                                                                  |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Observe Mass and changes of interval | [Input](rows.py), [alignment](align.py), [observations](observe.py). The reusable witnesses are in `observed.tsv`. `counts.tsv` retains the observed spelling inventory and counts.                                                                     |
| Find more placements                 | [Extension](extend.py) compares unpaired openings on other pages. [Audit](audit.py) checks page identities, matching flanks and every direct alignment by a second search. [Repetition](repetition.py) digests complete units and pairs.                |
| Decide on an interval                | [Positional votes](ballot.py), [Python writer](write.py), [driver](fast.py), [compiled votes](evidence.hpp) and [compiled writer](issue.cpp). [Conservation](certain.py) restricts evidence to complete observations.                                   |
| Learn a new opening                  | [Origins](origins.py) stores signed position counts on pages held apart from direct changes. [Probes](probe.py) supply a partial answer in a separate diagnostic.                                                                                       |
| Move a Collection                    | [Reorder](reorder.py) discovers three-piece alignments, [family](family.py) applies the leading one, and [its evaluation](family_score.py) tests actual continuations and structural recovery.                                                          |
| Repeat an earlier occupant           | [Echo](echo.py) finds a repeated first word and tests support from other occupants. [Its evaluation](echo_score.py) distinguishes lexical agreement, exact position and inverse success.                                                                |
| Apply both operations                | [Composition](compose.py) uses the current first unit at each step. [Its evaluation](compose_score.py) tries both inverse orders without knowing the path.                                                                                              |
| Check submissions                    | [Derived proposals](derive.py) use the original supplied side. [Sheet](sheet.py) verifies counts, ordering, source text and digests. [Outcomes](outcomes.py) and [scoring](score.py) keep the page-level comparisons and control counts.                |
| Check implementation                 | [Replay](replay.py) counts explicit triples of symbols and signed positions, checking every encoded count. It also compares the Python and compiled decisions on stable samples and checks the joint vote against an exhaustive scan of all placements. |

In each `*.answers.tsv` the first two columns are the source key and the
normalized supplied text. The interval tables record either `-` for abstention
or two zero-based endpoints and the exact inserted tokens. The stop endpoint is
exclusive. Some independent procedures replace the entire row. Composition
instead records the complete normalized proposals, with a blank column when
unavailable. Every submitted row omits only the shared final mark.

## Reading checks

The original votes can be counted without a corpus.

```sh
python3 -m ai.training.simple.shapes.readback score
```

This writes counts and paired disagreements under
`tmp/symbols/simple/shapes/reading/`. To check the assignments and the exact
packet contents against the recorded vote order, first regenerate the complete
ledgers as above and then run

```sh
python3 -m ai.training.simple.shapes.panel reading
python3 -m ai.training.simple.shapes.readback packets
```

The [panel sampler](panel.py) seals each packet before collecting any judgments.
Readers receive [these instructions](readers.md) and a single `bNNN.tsv` file,
with no key or other packet. Responses are four columns in packet order in
`reading/answers/bNNN.tsv`. The [aggregate procedure](readback.py) verifies each
digest, order, range, arm, case and assignment before archiving votes. New
readings are independent measurements and can disagree with the earlier ones.
