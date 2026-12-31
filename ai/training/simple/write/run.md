# Reproducing the writing experiments

Use Python 3.12 or later, a C++20 compiler available as `g++`, and a
little-endian machine. Run the commands from the repository root. This study
uses the standard libraries. No external model is loaded.

The [paired corpus](../../corpus/simple/) supplies the introductory paragraphs,
links and secondary cohorts. The [alignment study](../align/guide.md) supplies
strict and sequential training correspondences, and the rival strata for later
inspection. The [exchange study](../mobility/plan.md) supplies `exchanges.tsv`
and, for the single-step intervention checks, its majority and local ledgers
under `claims/`. The chosen writer is independent of the exchanges. The full
command uses them to run additional controls in the same job.

Raw files go to `tmp/symbols/simple/write/`. One selected-writer job rebuilds
training observations in memory and releases them when finished. The calibration
development run used about 560 MiB peak resident memory. A dense output can
occupy over a gigabyte. Run serially if memory is limited. Keep earlier
generated rows until the publication step or a later independent replay has
checked them.

## Reproduce the four-observation example

Only a C++ compiler is required for this small [example](README.md). Each
training row consists of an ordinary account and a second account separated by
one tab. The question has the same format, ending after the first word of the
second account.

```bash
toy=tmp/symbols/simple/write/toy
mkdir -p "$toy"
g++ -std=c++20 -O2 ai/training/simple/write/explain.cpp -o "$toy/explain"
printf '%b\n' \
  'a ( red ) east .\ta east .' \
  'a ( blue ) west .\ta west .' \
  'a ( purple ) up .\ta up .' \
  'a ( silver blue ) west .\ta west .' > "$toy/training"
printf 'a ( other ) north .\ta\n' | \
  "$toy/explain" "$toy/training" license_near concur 6
```

Change `other` in the question to `some other`. The majority still advances
three places from the opening parenthesis, but the new landing is the closing
parenthesis. This is why the original study also [looks at both ends](checks/)
of the omitted stretch.

## Write a continuation

Once the corpus is present, prepare the ordinary pairs and call the interactive
writer. These examples need no exchanges. Omit `--no-lexicon` when the exchange
table is available.

```bash
python3 -m ai.training.simple.write.prepare train
python3 -m ai.training.simple.write.live --no-lexicon \
  --source "The tower at Gull Head stands on the eastern side of the bay." \
  --prefix "The tower at Gull Head"
```

For many questions at once, supply one ordinary text, a tab, an optional Simple
prefix and a newline per question. No target ending is needed.

```bash
python3 -m ai.training.simple.write.live --no-lexicon < questions.tsv > replies.tsv
```

`--tokenized` accepts existing space-separated words. In either mode the words
are case-folded. The page number in interactive mode is the zero-based request
number. The four rows per request give copying, Simple only, the independent
combination and the selected paired writer. The `words` field contains only what
was added. A claimed End, an inability to continue, and the 36-position limit
give `end`, `pass` and `limit`. The stream can be empty after the tab to start a
complete account. The resulting statements have no independent fact check.

To follow the paired writer one turn at a time, run

```bash
python3 -m ai.training.simple.write.explain \
  --source "The tower at Gull Head stands on the eastern side of the bay." \
  --prefix "The tower at Gull Head" --steps 6
```

Read the final column for the new Mass and the next row for its effect on the
origin. `width` counts consecutive Masses matched in the ordinary account.
`stale` counts positions since such a match. The two vote columns give the
number of agreeing columns, support as a fraction of available observations, and
either a literal word or a displacement with its projected word. A missing
ballot is `-`. The actual plurality uses the Simple-first order. `fallback`
means the writer deferred to the independent combination. `agreed` means the
paired decision was accepted and concurred with that combination. `changed`
marks an accepted difference. At each new row, even the copying comparison uses
the prefix the **paired writer** has actually produced. The
[synthetic test](test_write.py) reproduces the
[four-observation example](procedure.md#an-example-with-invented-words) and
verifies the changed alignment, period and End.

## Recompute the development choice

The initial [design](design.md), [extensions](second.md),
[decision order](calibration.md) and [matched controls](interventions.md) are
separate from the [implementation](procedure.md).

```bash
python3 -m ai.training.simple.write.prepare train
python3 -m ai.training.simple.write.prepare calibrate
python3 -m ai.training.simple.write.run calibrate --pilot
python3 -m ai.training.simple.write.score calibrate --pilot
python3 -m ai.training.simple.write.calibrate
```

This prints `license_near concur` without updating the committed selection. Use
`--read-only` on the last command to recheck the choices with both sets of
scores present. The pilot now runs the additional controls alongside the
original rules. The original primary trace, spelling inventory, interval ledger
and long replies were byte-identical when rerun with the extra rules.

## Full comparison on one partition

After generating the strict, hidden and sequential training correspondences in
the [alignment study](../align/guide.md), prepare all writer training conditions
once.

```bash
python3 -m ai.training.simple.write.batch prepare
```

The following block uses development material. Set `part` to one of `calibrate`,
`dev`, `reserve` or `test` for the corresponding independent comparison. The
last two were opened only after the [decision protocol](freeze.md) was complete.

```bash
part=dev
python3 -m ai.training.simple.write.batch primary "$part"
python3 -m ai.training.simple.write.batch different "$part"
python3 -m ai.training.simple.write.batch rival "$part"
python3 -m ai.training.simple.write.batch controls "$part"
python3 -m ai.training.simple.write.compare paired "$part"
python3 -m ai.training.simple.write.compare rivals "$part"

for cohort in "$part" "different-$part"
do
  python3 -m ai.training.simple.write.turns "$cohort"
  python3 -m ai.training.simple.write.exchange "$cohort"
  python3 -m ai.training.simple.write.exchange "$cohort" --local
done

python3 -m ai.training.simple.write.direction.run "$part" "different-$part"
python3 -m ai.training.simple.write.direction.review "$part" "different-$part"
python3 -m ai.training.simple.write.recurrence.run "$part" "different-$part"
python3 -m ai.training.simple.write.recurrence.score "$part" "different-$part"
python3 -m ai.training.simple.write.recurrence.long "$part" "different-$part"
python3 -m ai.training.simple.write.publish "$part"
python3 -m ai.training.simple.write.results.verify "$part"
```

The last step for calibration also uses the pilot and choice tables.
`direction.run` and `recurrence.run` can generate several partitions together.
Only the training observations are shared. Every partition gets its own
vocabulary extension, question stream, output and score.
[Independent ballot replay](replay/) and [width checks](checks/reproduce.md)
have their own commands.

The [invented accounts](new/) and [additional reading](recurrence/) are
separate. The panel commands regenerate the exact ordering for the readers. To
check the archived responses, copy the two anonymous answer sheets into the
scratch directory.

```bash
python3 -m ai.training.simple.write.new.invented
python3 -m ai.training.simple.write.recurrence.run invented
python3 -m ai.training.simple.write.recurrence.long invented
python3 -m ai.training.simple.write.recurrence.panel sheets
cp ai/training/simple/write/recurrence/*.answers.tsv tmp/symbols/simple/write/recurrence/
python3 -m ai.training.simple.write.recurrence.panel report
python3 -m ai.training.simple.write.results.reading
```

## Check the calculation

```bash
python3 -m unittest ai.training.simple.write.test_write
python3 -m unittest ai.training.simple.write.results.test_verify
python3 -m unittest ai.training.simple.write.recurrence.test_recurrence
python3 -m unittest discover -s ai/training/simple/write/checks
g++ -std=c++20 -Wall -Wextra -Werror -O2 \
  ai/training/simple/write/direction/test.cpp -o tmp/symbols/simple/write/direction-test
tmp/symbols/simple/write/direction-test
sha256sum -c ai/training/simple/write/design.sha256
(
  cd ai/training/simple/write
  sha256sum -c writer.sha256
  sha256sum -c calibration.sha256
  sha256sum -c interventions.sha256
  sha256sum -c before.sha256
  (cd replay && sha256sum -c replay.sha256)
  (cd recurrence && sha256sum -c answers.sha256)
)
sha256sum -c ai/training/simple/write/checks/before.sha256
```

Each `results/<part>/generated.sha256` refers to the regenerated scratch files
from the root. `results.sha256` in that same directory checks the compact
tracked tables from within the directory.

## Files for inspecting a decision

- `ordinary.pairs` contains two text fields per row. The corresponding `.maps`
  file names both original ordinals. The writer reads only the paragraphs.
- `.questions` supplies an article number and ordinary text. A line with `+` in
  its first field supplies one additional Simple word. State resets on the next
  ordinary line. The generator answers the current request before reading the
  next line.
- `.words` records the Mass identities in order of first encounter, starting at
  line index two. All binary fields are little-endian unsigned 32-bit integers.
  Zero means End, one means Start, and `4294967295` means pass or padding after
  a stop.
- `.point` has one record per question. Page and cut precede the next-word
  decisions, ordered as on line one of `.labels`. `.six` has six values per
  method in the order of line two, with no extra fields per request. Use
  `.free.tsv` for the longer trials.
- `.trace` has 46 fields per opening. The first ten give source and target
  positions through the latest agreement, its width, width of the Simple
  alignment, winning and total votes there, earliest supporting article and cut,
  then the extended interval position and shape. Two nine-field blocks describe
  the Simple-first ballots on at least one and at least three pages. In each,
  read the column count, marked winner, supporting and total votes, first
  contributor's article, cut and actual next Mass, then most frequent literal
  word and its support. Values `2³⁰ + k` denote a displacement of `k` in this
  trace. Three six-field blocks record exchanges through each round, with
  support, preceding agreement, part of the replacement already written, source
  location, discovery round and answer.
- `.land.tsv` records only the main two-edge placements. `.gains.tsv` records
  gains of paired over base on six real positions with their individual decision
  changes. [The freeze notes](freeze.md) define those marks.

No article IDs or evaluation flags are training symbols. The C++ scorers, Python
cross-checks, paired comparisons, [reported tables](publish.py) and independent
readers run after answers have been issued.
