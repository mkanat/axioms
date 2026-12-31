# Reproducing the paired continuation study

Work at the repository root on little-endian Linux with Python 3.12 or later and
`g++` supporting C++20. The original runs used Python 3.14 and GCC 16.
Everything here uses the Python and C++ standard libraries. The programs
[share](../../prose/position.hpp) a memory-mapped paragraph layout with the
independent [prose experiments](../../prose/files.md).

## Without downloaded text

```bash
python3 -m unittest ai.training.revisions.continuation.test_positions ai.training.revisions.continuation.test_reading
python3 -m ai.training.revisions.continuation.live --demo --trace
python3 -m ai.training.revisions.continuation.live --demo replace --trace
python3 -m ai.training.revisions.continuation.live --demo twice --limit 36 --trace
```

The [tests](test_positions.py) include small exhaustive alignment and ballot
checks, a changed or removed hidden suffix, spelling IDs absent from training,
an intermediary supported on distinct pages, a free reply that needs a second
placement, and an artificial external source in a different order. The demo
trains on just three constructed pairs in a temporary directory.

## Data

Follow the [paired Wikipedia instructions](../../corpus/revisions/reproduce.md).
The writer needs `tmp/symbols/revisions/{train,dev,test}.leads.tsv`. Scoring
also reads the corresponding `.dates.tsv` files for development and test. One
training pass reads the lead pairs in order. It writes shared spelling IDs and a
byte digest of the exact input, plus the page count, both Mass counts,
case-folded identity count and number of spellings added. Every occurrence
receives its own position even for duplicates.

The [other exchange archive](../meaning/plan.md) supplies only an additional
control in `paths.tsv`. For those rows prepare the separate `train.pairs.tsv`
and run these steps if the archive is not already present.

```bash
python3 -m ai.training.revisions.meaning.positions find train
python3 -m ai.training.revisions.meaning.positions count train
python3 -m ai.training.revisions.meaning.evidence count train
```

The independent `external.tsv` also requires the
[2026 prose tables](../../prose/files.md), including
[literal ballots](../../prose/literal/README.md),
[overlap screens](../../prose/overlap/README.md) and the
[page and training indices](../../corpus/links/README.md). Omit the `transfer`
and `external` commands below if reproducing only the main results in a fresh
directory.

## Order of operations

Set the following variables once. Programs compile under `$work/bin`. Raw
training, question and issued files remain under `$work`. A complete run needs
roughly eight GiB of extra local storage for the training archive and under two
GiB per writing split, in addition to the source files. Several programs address
multiple GiB of memory-mapped files through random reads. Running them serially
with room in the file cache can greatly reduce I/O.

```bash
module=ai.training.revisions.continuation
work=tmp/symbols/revisions/continuation
saved=ai/training/revisions/continuation/results
sha256sum -c ai/training/revisions/continuation/before.sha256
python3 -m "$module.prepare" train
python3 -m "$module.run" train > "$work/index.log" 2>&1
cmp "$work/train/input" "$saved/train.input"
```

The [training cuts](results/train_cuts.tsv) and
[exchange counts](results/train_exchanges.tsv) reproduce counts printed by the
indexer. The former register exact openings as 0, a changed opening with zero
gap as 1, gaps one through six as 2 through 7, and longer gaps as 8. The latter
count observed exchanges by the two widths, including repeated spellings.

```bash
awk 'BEGIN{print "state\tcuts"} $1=="state"{print $2 "\t" $4}' \
  "$work/index.log" | cmp - "$saved/train_cuts.tsv"
awk 'BEGIN{print "old_width\tcurrent_width\toccurrences"}
    $1~/^[123]$/ && $2~/^[123]$/{print $1 "\t" $2 "\t" $3}' \
  "$work/index.log" | cmp - "$saved/train_exchanges.tsv"
```

Run once for `split=dev`, then once for `split=test`. The local archive must
already exist. Use the same training files for both. Issuing all controls and
writing free continuations precedes the first report. Here the recorded digests
refer to uncompressed question and answer bytes.

```bash
split=dev
python3 -m "$module.prepare" "$split"
python3 -m "$module.run" issue --split "$split"
python3 -m "$module.run" drafts --split "$split"
python3 -m "$module.run" unknowns --split "$split"
python3 -m "$module.transfer" --split "$split"

(
  cd "$work/$split"
  sha256sum input labels words old/{starts,text} current/{starts,text} \
    written/{methods,receipts,words.bin,origins,proposals,drafts,masked,other_pairs} \
    > decisions.sha256
)
python3 -m "$module.run" score --split "$split"
python3 -m "$module.run" external --split "$split"
python3 -m "$module.audit" --split "$split"
(
  cd "$work/$split"
  sha256sum -c decisions.sha256
)
cmp "$work/$split/decisions.sha256" "$saved/$split/decisions.sha256"
for table in "$work/$split/results/"*.tsv
do
  cmp "$table" "$saved/$split/${table##*/}"
done
```

The aggregate tables above come before the separate
[masked reading](reading.md). Compare them in a fresh output directory. Once
reader judgments are supplied, that directory includes reader-dependent files in
addition to the deterministic comparisons. The input digest on the first line of
each `input` file covers the six tab-separated fields and final newline of every
selected lead pair, in order.

`python3 -m "$module.run" pilot` reproduces the smaller development-only
rehearsal, including its own training index in `$work/pilot`. It uses no other
exchange archive or full-prose comparison. Follow with
`python3 -m "$module.audit" --split pilot`.

## Ask another question

With a local training archive, give [the live reader](live.py) any old paragraph
and any nonempty prefix. This process opens the training tables alone. Add
`--pilot` to use the smaller rehearsal archive instead.

```bash
python3 -m "$module.live" \
  --old 'The road crosses the valley near Pine Ridge.' \
  --prefix 'The road crosses the upper' \
  --rule base --rule marked --stride 6 --limit 36 --trace
```

This is an invented prompt. The full corpus can give a different reply from the
three-pair demo. `--trace` shows the principal paired proposal alongside each
generated opening even when the chosen comparison uses another source. For an
archived question `examples` instead shows both saved answers and later
outcomes. Its short list explicitly selects illustrative cases by outcome. Each
pair is attributed to Wikipedia contributors with a page address and the later
revision. The shown words are tokenized and case-folded.

```bash
python3 -m "$module.examples" --split dev --list
python3 -m "$module.examples" --split dev --page 4523170 --cut 7
```

### Several prompts in one process

To avoid reloading the vocabulary and recompiling for every prompt, keep a
reader open. This example builds a temporary three-pair archive. For the full
archive, import `ROOT` from `ai.training.revisions.continuation.prepare`, use
`folder = ROOT` and supply the two texts directly in place of the `demo_data`
call.

```python
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.revisions.continuation.live import Inventory, Reader, demo_data, write

with ExitStack() as stack:
    folder = Path(stack.enter_context(TemporaryDirectory()))
    old, opening = demo_data(folder, "twice")
    names = Inventory(folder)
    reader = Reader(stack, folder)
    for rule in ("base", "marked"):
        draft = write(reader, names.tokens(old), names.tokens(opening), rule, (6, 36))
        print(rule, names.show(draft.words), draft.stop)
        for step in draft.steps:
            if step.data.flags & 1:
                print(step.data.anchor, step.data.gap, step.data.before)
```

The three printed counts are the last old position aligned, the new gap, and the
number of literal positions before a proposed return. Six means all literal.
They refer to the principal proposal even if another rule writes the text.
`reader.ask(old_ids, opening_ids)` returns one receipt with all 44
[named replies](tables.md#choosing-a-rule). Use the same inventory on both sides
so a new spelling has the same identity in the two texts.

## Checks

[The audit](audit.py) reads all current and earlier inputs independently of the
scorer. It recomputes the eligible openings, first visible changes, and next and
six scores for four main rules. It compares all 44 outputs of the standalone
writer on a systematic subset of all openings and another subset of eligible
openings. Only the supplied old lead and visible prompt enter this process. The
spelling IDs absent from training are reassigned from the top of the available
range afresh for each query. It also replays several hundred complete drafts.

[The independent Python recount](recount.py) takes every third sampled opening.
It tries every pair of matching positions as an ordered origin, enumerates
continuous endings and searches complete alternating tuples in the training
tables. For sets of at most 1,024 voters, it counts literal or positional
replies, including rotated old sources. This verifies the lookup and voting
given the stored training observations. It does not recollect all training
positions from raw articles. The earlier
[corpus checks](../../corpus/revisions/README.md) address the construction of
those inputs.
