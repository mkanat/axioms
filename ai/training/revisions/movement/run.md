# Reproduce the movement study

Use the shared [revision preparation](../README.md) and both complete training
indices from [articles](../../corpus/articles/README.md) and
[prose](../../corpus/links/README.md). Run from the repository root with Python
3.12 or later on Linux with a C++20 `g++`. The Python code uses the standard
library and the repository's corpus readers. Scratch files, including licensed
text and prompts, stay under `tmp/symbols/revisions/movement`.

## Count training observations

The observation pass searches training passages for the signed exchanges defined
in the [protocol](plan.md). The second pass counts every exposure to each
resulting pattern in the old text. The
[paragraph order check](documents/plan.md) makes another pass to project just
the beginning and end of each retained paragraph. Keep the generated files for
queries and for auditing.

```sh
here=ai/training/revisions/movement
m=ai.training.revisions.movement
python3 -m unittest $(find "$here" -name 'test*.py' | sort)
for c in leads pairs
do
    python3 -m "$m.run" train "$c"
done
python3 -m "$m.neighbor.issue" train
python3 -m "$m.documents.run" train
python3 -m "$m.collect" hash --split train
```

To try a new paragraph, supply ordinary prose. The unrestricted suggestion can
be very unreliable. The neighbor query expects pretokenized text, including
spaces around punctuation.

```sh
python3 -m "$m.ask" 'Elisa is a former American tennis player.'
python3 -m "$m.neighbor.issue" ask 'Elisa is a former United States champion .'
python3 -m "$m.neighbor.issue" words 'United unusual university hour one historic'
```

To get alternative widths and put the reordered Collections back into your
paragraph, supply several prompts together. The program makes one full scan of
the training openings to obtain the requested positions.

```sh
python3 -m "$m.neighbor.construct" 'Elisa is a former United States champion.' \
    'Kim is a former American tennis player.'
```

## Separate forecasting from evaluation

Use `s=dev` for development and `s=test` only for the final held-out run. The
last forecasting command needs the corresponding plain 2026 prose, so wait until
that split can also be used. Both widths runs are separate. The article-prose
writer never reads the old-opening questions, and the old-opening writer never
reads held-out newer prose.

```sh
s=dev
for c in leads pairs
do
    python3 -m "$m.run" expose "$c" --split "$s"
    python3 -m "$m.run" issue "$c" --split "$s"
done
python3 -m "$m.documents.run" expose --split "$s"
python3 -m "$m.documents.run" issue --split "$s"
python3 -m "$m.neighbor.issue" issue --split "$s"
python3 -m "$m.neighbor.scope" issue old --split "$s"
python3 -m "$m.neighbor.scope" issue prose --split "$s"
python3 -m "$m.collect" hash --split "$s"
```

For movement inside a paragraph the ledger contains a row number and a rule
number plus position, or an abstention, per method. The shared source projection
is mechanical. Inference itself reads ordinary paragraphs without the metadata
or answers. For movements between paragraphs the separate ledger uses the older
indices and page grouping, without later order or wording. Verify the hashes
before scoring. The novelty search is used for test only. It reads every indexed
training paragraph in order once across each of the two editions. It uses only
forecast strings and the training indices.

```sh
if [ "$s" = test ]
then
    python3 -m "$m.novel" request --split "$s"
    python3 -m "$m.novel" scan --split "$s"
fi
for c in leads pairs
do
    python3 -m "$m.run" measure "$c" --split "$s"
    python3 -m "$m.audit" "$c" --split "$s"
    python3 -m "$m.robust" "$c" --split "$s"
done
python3 -m "$m.documents.run" check --split "$s"
python3 -m "$m.neighbor.check" --split "$s"
python3 -m "$m.neighbor.scope" check old --split "$s"
python3 -m "$m.neighbor.scope" check prose --split "$s"
if [ "$s" = test ]
then
    python3 -m "$m.novel" measure --split "$s"
fi
```

To inspect a recorded answer, use the original zero-based **2023 paragraph
number within the split**, as in this development example. The program shows the
earlier paragraph, signed movement of X relative to Y, support counts, first
training witness, forecast, later paragraph and precise revision URL.

```sh
python3 -m "$m.replay" leads 4046 --split dev --method majority
```

## Reproduce the ratings and tables

The [reading protocol](reading.md) explains how to obtain independent
evaluations. For a replay using the actual recorded ratings, regenerate the
packets, then check every saved item against its assigned packet. The table
builder also checks the full totals across the main, concentration and novelty
results. Complete the development and test steps first. The first three commands
also regenerate the scale comparison on the development questions.

```sh
python3 -m "$m.run" pilot leads
python3 -m "$m.run" pilot pairs
python3 -m "$m.scale"
python3 -m "$m.panel" --split test
python3 -m "$m.readings" --split test --saved "$here/results/readers.tsv"
python3 -m "$m.collect" tables --split test --panel \
    --output tmp/symbols/revisions/movement/replay
diff -r "$here/results" tmp/symbols/revisions/movement/replay
```

Fresh evaluations use `p1`, `p2`, `q1` and `q2` under
`tmp/symbols/revisions/movement/full/test.reading`, each with a distinct reader.
Keep answer files beside the input packets with the corresponding `.txt` suffix
and run `readings` without `--saved`. An independent new reading can disagree
with the recorded one.

## Internal rehearsal and checks

For a smaller exercise requiring only development on the revision side, use
`python3 -m "$m.run" pilot leads` and the same command with `pairs`. These
subdivide the shared development pages deterministically. The pilot switch on
the neighbor commands points to those separate files. Pilot novelty is a
software check only, repeating the same small prose index twice. It measures no
exposure to the two full training snapshots.

The tests compare interval discovery to the [direct enumeration](oracle.py) on
16,400 constructed examples, verify alignment, page counts, eligibility,
controls, scoring, disjoint positional evidence, origin changes, letter voting,
independent prompt projections, masking and reader accounting. The novelty test
enumerates small strings and edge cases against a raw paragraph index. On the
actual held-out data [audit.py](audit.py) checks the assigned partition of every
page. It independently reconstructs the observed movements, alternative
locations and matches of every majority or whole-policy decision, all local hits
by the unrestricted writer and every row numbered 619 modulo 997. The
alternative matcher indexes the first two literal columns in reading order. It
then asks the same writer to resolve the recovered set of alternatives.
