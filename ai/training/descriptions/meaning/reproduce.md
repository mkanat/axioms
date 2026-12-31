# Reproducing the correspondence study

Run commands from the repository root after preparing the
[paired article rows](../../corpus/descriptions/files.md) and
[visible questions](../checks/plan.md). Use the cleaned description rows. The
Python code needs the standard library in Python 3.12 or later, and invokes g++
with C++20 for the row scans and the main votes. Scratch records use
little-endian 32-bit integers. The small tables and hashes here survive deletion
of all scratch files. The numbered corpus, every observation and every proposed
reply can be rebuilt in the ignored working directory.

```sh
d=ai/training/descriptions/meaning
m=ai.training.descriptions.meaning
work=tmp/symbols/descriptions/meaning
sha256sum -c "$d/initial.sha256" "$d/discovery.sha256"
sha256sum -c "$d/write/plan.sha256" "$d/intervals/plan.sha256"
sha256sum -c "$d/extension.sha256" "$d/cycle/plan.sha256" "$d/cycle/issued.sha256"
python3 -m unittest "$m.test_discover" "$m.test_reserve" \
  "$m.lineage.test_history" "$m.write.test_write" \
  "$m.write.test_score" "$m.write.test_transport" \
  "$m.intervals.test_intervals" "$m.cycle.test_cycle"
```

The [independent readings](checks/reproduce.md) have their own reservations,
instructions and replay artifacts. Reader responses were collected externally to
all the code that discovers partners or writes.

## Rehearsal

The small rehearsal runs discovery anew on development alone. The last fifth
splits into separate observation and request rows. This rehearsal checks the
mechanics and motivated refinements. It cannot assess previously unknown
spellings because the whole development vocabulary was numbered together. The
main experiments instead number training first, then extend that vocabulary on
the visible questions in each new split.

```sh
python3 -m "$m.discover" dev
python3 -m "$m.reserve" dev
python3 -m "$m.audit" dev
python3 -m "$m.replay" dev
python3 -m "$m.replay" dev --reserve
python3 -m "$m.lineage.history" dev
python3 -m "$m.lineage.history" dev --summary
python3 -m "$m.write.run" training --pilot
python3 -m "$m.write.run" blank --pilot
python3 -m "$m.write.run" prefix --pilot
python3 -m "$m.write.admit" dev --pilot --ratio 128
python3 -m "$m.write.verify" dev blank --pilot
python3 -m "$m.write.verify" dev prefix --pilot
python3 -m "$m.write.evaluate" dev --pilot --ratio 128
python3 -m "$m.intervals.learn" --pilot
python3 -m "$m.intervals.choose" dev --pilot
python3 -m "$m.intervals.grade" dev --pilot
python3 -m "$m.cycle.choose" dev --pilot --ratio 128
python3 -m "$m.cycle.grade" dev --pilot --ratio 128
```

## Discovery, then the reserved training fifth

The [discovery run](discovery.md) numbers all training words, then uses only A,
B and C to count evidence and decide correspondences. For scale, that step took
18 minutes 34 seconds on one core in the original run with a peak resident size
of 529,140 KiB. The first line of the following block includes all alternative
elections. The replay checks read the actual numbered records. The independent
ballot implementation uses exact fractions. The small rehearsal also compares
all observed article memberships by exhaustive set operations.

```sh
python3 -m "$m.discover" train
sha256sum -c "$d/issued.sha256"
python3 -m "$m.reserve" train
python3 -m "$m.lineage.history" train
python3 -m "$m.lineage.history" train --summary
python3 -m "$m.audit" train
python3 -m "$m.replay" train
python3 -m "$m.replay" train --reserve
python3 -m "$m.write.run" training
python3 -m "$m.intervals.learn"
```

In `$work/train`, `edges.tsv` records every recurring pair from the final round,
even the unsuccessful ones. For each pair, `usage.tsv` gives the independent
check in R. The [lineage check](lineage/plan.md) additionally recovers
observations omitted by the requirement for recurrence. `history.tsv` records
this for the final choices. All group counts are per partnership. The same
article can support multiple partnerships.

## Separate runs for questions and scoring

Use `split=dev` for all the commands below first. In the shared test the order
matters. The complete answers from the paragraph alone are issued first. The
selected version uses the fixed
[coverage criterion](write/plan.md#inputs-order-and-limits) on development.
Neither target wording nor score enters this choice. The original test kept the
target files unavailable to these writers. In a reproduction, run the same
programs on the matching release. `write.run` reads only the designated request
file and prepared training observations. Split names address files, and ordinals
preserve output order.

```sh
split=dev
python3 -m "$m.write.run" blank --split "$split" --ratio 32
python3 -m "$m.write.run" blank --split "$split" --ratio 128 --reuse
python3 -m "$m.write.publish" "$split" blank
ratio=$(awk 'NR == 2 {print $3}' "$work/write/train/selection.tsv")
python3 -m "$m.write.admit" "$split" --ratio "$ratio"
python3 -m "$m.write.verify" "$split" blank --ratio "$ratio"
python3 -m "$m.cycle.choose" "$split" --ratio "$ratio"
python3 -m "$m.seal" "$split" blank > "$work/$split.blank.sha256"
```

Each ratio is the inverse of the minimum discovery fraction. `--reuse` keeps the
existing encoding of the exact same visible questions. The
[admission control](write/admission.md) receives an already issued choice of X.
It checks exact equality on every blank request when restoring the original
restrictions. The common audit receives two copies named `meaning` for the
primary writer and `meaning_raw` for unchanged example retrieval.
[Reading the replies back](cycle/plan.md) uses the same paragraph and the whole
issued replies exclusively. Its `choices.tsv` records every decision. An R
switches the answer to the replacement. An I keeps the initial one. B and N
represent ties which keep the initial answer. On a binary comparison they mean
both qualified or neither did. On a literal comparison they indicate a positive
or a zero tie.

After sealing all whole responses, repeat the writing step on one opening at a
time. Do not run the reverse direction until independent release of the complete
descriptions.

```sh
python3 -m "$m.write.run" prefix --split "$split" --ratio 32
python3 -m "$m.write.run" prefix --split "$split" --ratio 128 --reuse
python3 -m "$m.write.publish" "$split" prefix
python3 -m "$m.write.verify" "$split" prefix --ratio "$ratio"
python3 -m "$m.seal" "$split" prefix > "$work/$split.prefix.sha256"
```

The [reverse writer](intervals/plan.md) reads only the short descriptions and
the fixed training evidence. The last three programs perform comparisons with
the withheld words. After development, set `split=test` and repeat the blank,
prefix and reverse steps in the same order. Keep the selection file from
development.

```sh
python3 -m "$m.intervals.choose" "$split"
python3 -m "$m.seal" "$split" intervals > "$work/$split.intervals.sha256"
python3 -m "$m.write.evaluate" "$split"
python3 -m "$m.cycle.grade" "$split" --ratio "$ratio"
python3 -m "$m.intervals.grade" "$split"
```

Compare the sealed decisions with the released digests before interpreting any
difference in score. The training digest includes only the evidence compiled
after discovery and the ratio selected on development.

```sh
python3 -m "$m.seal" train training > "$work/training.sha256"
cmp "$work/training.sha256" "$d/results/training.sha256"
for part in blank prefix intervals
do
  cmp "$work/$split.$part.sha256" "$d/results/$split.$part.sha256"
done
```

The optional comparison with [reader responses](checks/writing.md) requires the
separately reproduced and issued response table. Use only after all other
answers have been sealed.

```sh
python3 -m "$m.write.agreement" test --ratio "$ratio" --readings
```

## Reading the scratch files

Under `$work/write/train`, the directories are named for split and task, then
ratio. The `answers`, `cross`, `compose` and `admit` subdirectories contain the
answers, one line per question, including each abstention. Trace files hold only
applicable cases and record the actual witness. Intervals in the prose and the
short description have zero-based starts. The signed marks refer to the nearest
end of the alignment interval. Bit 0 of an edit mask is the first word of the
**entire** reply before the cut.

In the reverse direction, `$work/intervals/train` holds both the elected roles
with a nonempty interval between the ends and the contents observed there. In
its split subdirectory, `varied.tsv` records one decision for every question.
The remaining tables separate success anywhere in the paragraph from
continuation at the first occurrence of the predicted opening. All references to
a short text or paragraph mean the case-folded, space-tokenized release
including punctuation.

To ask about an additional single paragraph, run the following command after
preparing the full training examples and building the writers. Use one space
between Masses, including punctuation, and omit `--prefix` to ask from Start.
The command shows the issued tail and witness for both same-partnership and
changed-partnership writers.

```sh
python3 -m "$m.write.run" ask --ratio "$ratio" \
  --paragraph "An invented paragraph in English ." --prefix "example"
```
