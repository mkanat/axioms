# Repeat the expansion experiments

Run from the root with Python 3.12 or later, a C++20 compiler available as `g++`
and a little-endian host with 32-bit unsigned integers. The
[small case](small.tsv) and unit tests need no downloads. The full experiments
use the [Wikipedia snapshots](../../corpus/links/) and their
[clean descriptions](../../corpus/descriptions/files.md). Use the same splits
throughout. All derived training text, machine-readable ledgers, temporary
programs and unredacted prompts remain in the ignored `tmp/symbols/` tree.

## Try four examples

```sh
d=ai.training.descriptions.expand
python3 -m "$d" --small --again --limit 24
python3 -m "$d" --small --description "village near the indigo river" \
  --opening "Cedar Vale is a village near the" --limit 24
python3 -m "$d" --small --description "an engraver from the south" \
  --name "Mira Penn"
python3 -m unittest "$d.test_examples" "$d.test_expand" "$d.replay.test_replay" "$d.test_readings" \
  "$d.occupied.test_occupied" "$d.slots.test_slots" "$d.passages.test_passages" "$d.test_return"
```

The example builds temporary tables from thirteen fictional observations. It
passes exactly the words shown to the writers. With an explicit name, it also
runs the original and revised statement rules when there is a supported
connector at that width. The other lines are single-source prose extensions
selected by the first decision. Each reports its zero-based training article
ordinal and the number of preceding positions in the selected row. End means the
source actually ended. Limit means we stopped displaying it. Without an opening,
supply just `--description`. Omit `--small` for the full training tables after
the preparation below.

The [worked example](worked.md) follows the third request. With `--again`, the
extra lines show one [new decision](walk.py) after every six positions. Each
line gives the earliest winning source, its cut, the exact six-position vote
count among surviving observations, the number of consecutive matching Masses
immediately before the origin and any exchange attempted. A displayed `+1` for
an exchange indicates the first affected position in this six, even when a
longer change began earlier. `also in prefix` marks an exchange in the selected
earlier row before the origin.

## Prepare the shared observations once

Use the cleaned `train.clean.txt` with `train.first.txt`, keeping one row for
every ordinal of `train.pages`. The [paired encoding](../write/encode.py)
retains an empty row for either missing side. The
[sorted positions](../write/sites.cpp) must include the article boundaries. The
returned-description experiment uses the [other writer](../write/decisions.md)
and its [additional comparison](../write/breadth/plan.md).

```sh
d=ai.training.descriptions.expand
x=ai/training/descriptions/expand
sha256sum -c "$x/design.sha256"
sha256sum -c "$x/panel.sha256"
sha256sum -c "$x/occupied/authors.sha256"
sha256sum -c "$x/occupied/design.sha256"
sha256sum -c "$x/slots/question.sha256"
sha256sum -c "$x/before.sha256"
```

If the [shared index](../write/plan.md) under
`tmp/symbols/descriptions/write/index/` is already complete, skip the next two
commands. They are needed only once per preparation. The first expects the
target directory to be absent.

```sh
python3 -m ai.training.descriptions.write.encode
python3 -m ai.training.descriptions.write.run sites
```

The writer itself uses only the paired index. Additional
[overlap files](../../prose/files.md) and
[phrase lookup tables](../checks/exposure.py) are required for the post-writing
exposure checks. Use the complete training prose here, including paragraphs
beyond the first.

```sh
python3 -m "$d.run" seams
python3 -m "$d.occupied.learn"
python3 -m "$d.withheld" prepare
```

`seams` writes `closed` and `broad` under `tmp/symbols/descriptions/expand/`. It
includes an additional run with one group of initial spellings omitted.
`withheld prepare` builds the remaining four partitions. `occupied.learn`
records support for positions of each connector and its possible alternatives.

## One split at a time

Use `s=dev` for development. After fixing all rules use `s=test` for the
held-out comparison. The [projection](project.py) writes what the
[program](write.cpp) is allowed to read. Each line is a request index,
description length, supplied opening length and those two sequences of IDs. The
writer never receives the title or an offset into the withheld long row. An
isolated zero-cut run of `project` with `--cut 0` needs only the short
description file for that split. Scoring requires both files.

```sh
s=dev
python3 -m "$d.project" "$s"
python3 -m "$d.run" "$s"
python3 -m "$d.effects" "$s"
for k in 8 2 0
do
  python3 -m "$d.novel" "$s" --cut "$k"
done
```

`run` supports `--cut 8 --study primary` and analogous restrictions to split a
long job. It also writes the matched `swap` control at each cut and the
additional `masked` control at eight. The last of these has to examine many
possible exchanges, even for very common descriptions. The entire unrestricted
run is CPU-intensive. One development machine needed about 33 minutes for that
control alone while other studies shared the same disk. `effects` verifies that
removing already absent descriptions changes no records.

```sh
for k in 8 2
do
  python3 -m "$d.draft" "$s" --cut "$k"
  python3 -m "$d.longer" "$s" --cut "$k"
  python3 -m "$d.cycle" "$s" --cut "$k"
done
```

The two versions of each long writer see the same starts. The first six words or
earlier End are checked against the original ledger. The return path receives
only a file of deduplicated proposed prose, including the unchanged opening as a
control. It gives back descriptions before any comparison. It compiles separate
readers under the work tree and links their `index` directory to the shared
training tables.

```sh
for m in broad closed width modal width_modal
do
  python3 -m "$d.seat" "$s" "$m"
  python3 -m "$d.statements" "$s" "$m"
  python3 -m "$d.seat" "$s" "$m" --mask
  python3 -m "$d.statements" "$s" "${m}_masked"
done
python3 -m "$d.withheld" "$s" --base broad
python3 -m "$d.withheld" "$s" --base width_modal
python3 -m "$d.occupied.articles" "$s"
python3 -m "$d.slots.issue" "$s"
python3 -m "$d.slots.score" "$s"
python3 -m "$d.record" "$s"
```

The `seat` and `statements` commands at cut two treat the first two positions as
an explicit name. Their complete prose continuation files use the
[shared format](../checks/plan.md). The `slots` commands answer the
[four-choice question](slots/plan.md) and check an intervention on the
unrestricted continuation. They also use cut two.

## Fictional challenges

Follow the [first panel](panel.md) and [follow-up](occupied/) to regenerate
their packets and verify the archived readings. Then run these additional
checks. The exposure check uses both training indexes. The two `slots` commands
are for the independent authors' new targets, held separately from the earlier
panels.

```sh
python3 -m "$d.occupied.articles" invented
python3 -m "$d.freshness"
python3 -m "$d.slots.issue" missing
python3 -m "$d.slots.score" missing
python3 -m "$d.record" challenge
```

## Article readings

Use the [longer passage experiment](passages/plan.md) after the reserved `draft`
ledgers are available. The first command regenerates the individual displays,
and the second checks the sealed grade archive against those displays. In the
initial experiment separate blind readers each returned one file under
`tmp/symbols/descriptions/expand/passages/responses/` before a single `collect`
created the archive.

```sh
python3 -m "$d.passages.study" issue
python3 -m "$d.passages.study" score
python3 -m "$d.record" passages
```

The `record` commands copy numeric tables and hash source ledgers into
`ai/training/descriptions/expand/results/<part>/`. To verify a regeneration
against the original digests, replace those commands with
`sha256sum -c "$x/results/<part>/records.sha256"`, substituting the appropriate
part among `dev`, `test`, `challenge` and `passages`.

## Where to look

Under `tmp/symbols/descriptions/expand/` the files for each part expose the
following intermediate decisions and reports.

| Path                                                                     | Contents                                                                                                                                   |
| ------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------ |
| `<split>/<k>/input`, `keys`, `swap`, `unknown`                           | Visible ID rows, source ordinals and swap partners, alternative requests, spellings absent from the paired index                           |
| `<split>/<k>/*.ledger`                                                   | [One decision per method](ledger.py) with votes, source IDs, offsets and proposed continuations                                            |
| `<split>/<k>/effects.tsv`                                                | Counts, eligibility and paired gains and losses. `up6` and `down6` require six real author positions. `up` and `down` allow an earlier End |
| `<split>/<k>/exposure.tsv`                                               | Full sixes touching an exchange. `joined` excludes runs already present in the training texts or either supplied row                       |
| `<split>/<k>/groups`, `drafts`, `long.tsv`                               | Overlapping sample memberships, [all longer decision traces](draft.py) and counts for each writing rule                                    |
| `<split>/<k>/return.prose`, `cycle.tsv`, `recovery.tsv`, `decisions.tsv` | Reverse inputs, returned descriptions, recoveries and gains from letting the return break a tie                                            |
| `<split>/2/<method>/`                                                    | Statements, observations, source ordinals and `effects.tsv` for the named selection                                                        |
| `<split>/2/*.held.tsv`                                                   | Results after withholding each spelling from the initial description position                                                              |
| `invented/seen.tsv`                                                      | Exposure of judged proposals before and after removing the name and closing Mass                                                           |
| `occupied/<split>/effects.tsv`                                           | Results for observing a connector already partly present                                                                                   |
| `slots/<part>/`                                                          | Empirical `geometry.tsv`, `observed` tables, `elected.tsv` before scoring, then `choices.tsv` and changes on unrestricted continuations    |
