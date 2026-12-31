# Reproduce the exchange study

Run from the repository root. The study used Python 3.14.11, its standard
library and GCC 16.2.1 with C++20 on little-endian Linux. Unicode case tables
may differ across Python releases. The Python programs compile the readers under
ignored scratch directories. Allow several GiB for local inventory and forecasts
in addition to the shared corpora.

Prepare the [paired paragraphs](../../corpus/revisions/README.md),
[reference index and repetition lists](../../corpus/links/README.md),
[English dictionary](../../corpus/entries/README.md) and
[literal source markers](../../corpus/entries/markup/README.md) by their
respective instructions. Use their licenses and provenance when displaying
examples. Only paired text participates in learning. The repetition lists remove
known complete copies from held-out evaluation. Dates, dictionary labels and
reference destinations are reserved for scoring.

## Rehearse on development articles

```sh
d=ai/training/revisions/meaning
q=tmp/symbols/revisions/meaning
m=ai.training.revisions.meaning
python3 -m unittest "$m.test_meaning" "$m.test_transfer" "$m.verify.test_replay" "$m.test_check_training"
python3 -m "$m.positions" find dev
python3 -m "$m.positions" count dev
python3 -m "$m.evidence" count dev
python3 -m "$m.sample" dev
python3 -m "$m.evidence" compare dev
python3 -m "$m.evidence" choose dev
python3 -m "$m.check_windows"
python3 -m "$m.check_usage"
python3 -m "$m.check_matrix"
python3 -m "$m.pilot"
python3 -m "$m.transfer" save pilot
python3 -m "$m.contexts" pilot
python3 -m "$m.transfer" predict pilot
python3 -m "$m.quartets" pilot
python3 -m "$m.assign" pilot
python3 -m "$m.review" pilot
python3 -m "$m.review_assign" pilot
python3 -m "$m.review_transfer" pilot
python3 "$d/verify/replay.py" issue pilot
python3 "$d/verify/replay.py" compare pilot
```

The first three checks reconstruct the windows, ordinary samples and comparison
fields independently on the smaller data. The [second writer](verify/README.md)
replays the 38 fields of every rehearsal answer. The pilot contains only
development data. It trains on article numbers not divisible by four and asks
about the others. Its derived sources and held-out judgments live in
`$q/pilot/source` and `$q/pilot/held`. The complete development inventory serves
as an implementation check, with no role in later training.

## Learn from the paired training text

```sh
python3 -m "$m.positions" find train
python3 -m "$m.positions" count train
python3 -m "$m.evidence" count train
python3 -m "$m.sample" train
python3 -m "$m.evidence" compare train
python3 -m "$m.evidence" choose train
python3 -m "$m.transfer" save dev
python3 -m "$m.profile" train
```

The two reads through the large paired training file are `positions find` and
`sample`. The former compares the two versions of each changed paragraph. The
latter takes only unchanged paragraphs on entirely separate articles. The split
argument to `transfer save` selects the source used to answer that split. Both
dev and test use the same full training table.

The local files in `$q/train` support reinspection. IDs are assigned in
encounter order, starting at one. Zero means unavailable. Lists on disk include
the initial empty entry.

| Artifact                    | Interpretation                                                                                           |
| --------------------------- | -------------------------------------------------------------------------------------------------------- |
| `windows`                   | Uncollapsed addresses, raw span text and four exterior words                                             |
| `centers`, `sides`, `forms` | Spellings, exterior Masses, then exterior vocabulary extended for ordinary samples                       |
| `edits`                     | Nine unsigned integers per observation in [positions.py](positions.py), including the index into windows |
| `arcs`, `pathways`          | Undirected observed exchanges and indirect proposals, detailed in [evidence.py](evidence.py)             |
| `samples`, `ranges`         | The ordinary article and four exterior IDs per visit, plus sample offsets and total page counts          |
| `*.positions`               | Comparison of two ordinary samples after removing shared articles                                        |
| `*.scores`, `*.choices`     | Every support value and all uniquely preferred partners, before label lookup                             |
| `partners`                  | The narrower repeated partner panel for transfer back to ordinary positions                              |

## Verify the learned records

The [full check](check_training.py) uses Python page sets and spellings to
reconstruct all direct exchanges and the paths through third terms. It starts
from the recorded individual observations and sorts their addresses. The next
pass tests the size, order and eligibility of every ordinary sample, then
compares the nine overlap fields against a set calculation. The last pass checks
all the saved directed scores, first and reverse lookups, unique winners and
abstentions. Run the passes as separate processes to release each set of working
records before starting the next.

```sh
for s in dev train
do
  for stage in links usage choices
  do
    python3 -m "$m.check_training" "$stage" "$s"
  done
done
```

The full check starts from the exchange and ordinary-use records. The checks
against the original paragraphs for extracting these records run on the smaller
development inventory. The [separate replay](verify/README.md) checks answers to
construction requests using the full inventory.

## Issue questions and answers

Run each block separately, first with `s=dev`, later with `s=test`. The
extraction for dev is already part of rehearsal. The test preparation reads its
paired text for the first time.

```sh
s=dev
python3 -m "$m.requests" "$s" prepare
python3 -m "$m.requests" "$s" write
python3 -m "$m.witnesses.record" "$s"
python3 -m "$m.witnesses.pairs" "$s"
python3 -m "$m.quartets" "$s"
python3 -m "$m.assign" "$s"
python3 -m "$m.contexts" "$s"
python3 -m "$m.transfer" predict "$s"
python3 -m "$m.blind" "$s"
python3 -m "$m.check_packets" "$s"
python3 "$d/verify/replay.py" issue "$s" --sample 4096
python3 "$d/verify/replay.py" compare "$s" --sample 4096
```

Keep the answer keys and the passages out of the prediction programs. Each
forecast under `$q/$s` has a restricted input.

| Question                      | Input         | Forecast      | Scoring key                           |
| ----------------------------- | ------------- | ------------- | ------------------------------------- |
| What might replace X here?    | `questions`   | `answers`     | `windows` after the alphabetic screen |
| Which terms replaced which?   | `assignments` | `predictions` | `solutions`                           |
| Which contexts were occupied? | `contexts`    | `placements`  | `contexts.key`                        |

## Score and verify

```sh
python3 -m "$m.review" "$s"
python3 -m "$m.witnesses.score" "$s"
python3 -m "$m.witnesses.audit" "$s"
python3 -m "$m.review_assign" "$s"
python3 -m "$m.review_transfer" "$s"
python3 -m "$m.labels" "$s"
python3 -m "$m.score" "$s"
```

Score the external dictionary only once. Test reference scoring requires the
earlier development display inventory. Readers follow the
[reading procedure](reading_protocol.md) only on the test split.

```sh
python3 -m "$m.score" dictionary
python3 -m "$m.readings" "$d/ballots.txt" test
```

The [initial manifest](before.sha256) records the methods, reader instructions,
the [training artifact hashes](forecasts.sha256) and the
[development artifact hashes](development.sha256). It was made before
independent labels or test applications were opened. The separate
[dictionary reconstruction](recheck/README.md) checks all individual labeled
directed scores, including independent comparison of aggregate decisions. The
[boundary follow-up](offsets/README.md) has its own later manifest identifying
its time of selection relative to the dictionary check. The
[witness comparison](witnesses/README.md) also has a separate manifest. It was
prompted by the [development-only scale check](size/README.md) and reuses the
original writer's answers.

Run the hash checks after training and the development forecasts. The first
command needs only the checked-in files.

```sh
sha256sum --quiet -c "$d/before.sha256"
sha256sum --quiet -c "$d/forecasts.sha256"
sha256sum --quiet -c "$d/development.sha256"
```

The [result tables](results/README.md) contain counts and no excerpts. The
following commands compare the files with regenerated outputs.

```sh
for table in scan observed screen count.txt usage compare.txt arcs.coverage pathways.coverage
do
  printf '[%s]\n' "$table"
  cat "$q/train/$table"
done | diff - "$d/results/training.txt"
for table in writing assignment transfer
do
  diff "$q/pilot/held/$table.txt" "$d/results/pilot.$table.txt"
  diff "$q/$s/$table.txt" "$d/results/$s.$table.txt"
done
for source in dictionary "$s"
do
  for role in arcs pathways
  do
    for table in choices open
    do
      name="$source.$role.$table"
      diff "$q/$name" "$d/results/$name.txt"
    done
  done
done
```

## Try a proposal

```sh
python3 -m "$m.lookup" 'prior to' before
python3 -m "$m.suggest" 'it happened [prior to] the vote .'
```

The first prints the evidence and witness addresses. The second supplies one old
expression to the conditional writer. Separate punctuation with spaces. The
beginning and end each count as one boundary. Only the two nearest positions on
each side are visible. Output is case-folded and preserves the rest of the
supplied words. These are recorded or proposed changes, with no guarantee of
semantic equivalence. Add `--pilot` to `suggest` for the small rehearsal or
`--dev` to `lookup` for the full development inventory.
