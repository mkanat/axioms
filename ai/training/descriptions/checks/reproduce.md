# Repeating the checks

Run from the repository root using Bash, the repository Python environment and a
C++20 compiler. The ordinary experiments use no external language model. The
examples below give the commands for development. Use the corresponding held-out
split only after freezing the choices and issuing the data in stages.

First prepare the [article rows](../../corpus/descriptions/) including
`train.clean.txt` and `train.first.txt`, the complete
[training paragraph index](../../corpus/links/index/) and the separate
[paragraph overlap screen](../../prose/overlap/). The overlap screen is needed
only for scoring. All paths below point to local, ignored material except the
published count sheets.

```bash
study=ai.training.descriptions.checks
source=ai/training/descriptions/checks
data=tmp/symbols/descriptions
writer=$data/write
checks=$data/checks
meaning=$data/meaning
split=dev
export LC_ALL=C

sha256sum -c "$source/requests.sha256" "$source/design.sha256"
python3 -m "$study.prepare"
```

The [request manifest](requests.sha256) fixes the input path and the simple
controls. The [design manifest](design.sha256) fixes the other measurement
programs, the chosen rules and their protocols. These checksums predate release
of either row of the held-out task. Summaries and checks on published counts can
still be added. They read the tables from those fixed programs.

The prepared label index stores a separator after every article, including
missing labels. It round-trips every position and checks the order of all
occurrence lists. The separate `class` table maps each label to the earliest
identical training row's position. `rank` contains these representatives and
their full multiplicities. A repeated call checks that the source file still
matches the cache.

## Issue prompts in order

1. Issue Start requests using first paragraphs alone. The simple controls
   likewise use no evaluation descriptions. They do not consult other questions'
   results when choosing an answer. Temporary word IDs preserve exact equality
   against training words.

   ```bash
   python3 -m "$study.requests" "$split" blank
   python3 -m "$study.controls" "$split"
   ```

2. Produce and seal the original whole answers in
   [the writing study](../write/plan.md), the
   [additional comparisons](../write/breadth/plan.md), the
   [direction study](../write/direction/plan.md) and the
   [selective writing study](../meaning/write/plan.md). The second study
   supplies `selected` and `selected_raw` aliases in separate manifests. Use
   those fixed responses in all subsequent comparisons.

3. Only then release description openings. These include the final position. A
   writer must answer before seeing a later opening. Run and seal the
   corresponding continuation studies.

   ```bash
   python3 -m "$study.requests" "$split" prefix
   ```

4. Once replies are fixed, measure hidden-answer exposure. Do not feed this
   ledger to the writers.

   ```bash
   python3 -m "$study.inventory" "$split"
   ```

## Compare all the matched answers

The original writer manifests name the primary responses. Keep later selected
aliases separate so new files cannot silently extend this roster. The first file
of each scoring command sets its reference.

```bash
mapfile -t starts < <(awk '$2 ~ /\.blank\.tsv$/ {print $2}' "$writer/$split.blank.sha256")
mapfile -t tails < <(awk '$2 ~ /\.prefix\.tsv$/ {print $2}' "$writer/$split.prefix.sha256")

python3 -m "$study.score" "$split" "$writer/$split.shared.blank.tsv" \
    "${starts[@]}" "$checks/controls/$split."*.blank.tsv
python3 -m "$study.crosscheck" "$split" blank
python3 -m "$study.score" "$split" "$writer/$split.shared.prefix.tsv" \
    "${tails[@]}" --prefix
python3 -m "$study.crosscheck" "$split" prefix

python3 -m "$study.score" "$split" \
    "$writer/$split."{selected_raw,selected,shared,repeated,wider}.blank.tsv \
    --batch chosen
python3 -m "$study.score" "$split" \
    "$writer/$split."{selected_raw,selected,shared,repeated,wider}.prefix.tsv \
    --prefix --batch chosen

for mode in blank prefix
do
    python3 -m "$study.overlay" "$split" "$mode" issue
    python3 -m "$study.overlay" "$split" "$mode" score
done
```

The independent comparison checks the initial response digests, question counts,
page counts, first decisions, complete matches, gain and loss counts, stopping
decisions and sensitivity to the ten most helpful articles. It requires
agreement in all 18 quantities for all 145 whole and 48 continuation groups.
Fallback experiments have distinct response digests and are never merged into
the primary manifests.

## Check new combinations

```bash
complete=(
    "$writer/$split."{repeated,shared,donor,selected,selected_raw,wider}.blank.tsv
    "$writer/direction/$split."{open_left_raw,open_right_raw,open_left,open_right,parallel_raw,parallel}.blank.tsv
    "$meaning/$split."{meaning,meaning_raw}.blank.tsv
)
remaining=(
    "$writer/$split."{repeated,shared,wider,selected,selected_raw}.prefix.tsv
    "$meaning/$split."{meaning,meaning_raw}.prefix.tsv
)

python3 -m "$study.inventory" "$split" "${complete[@]}"
python3 -m "$study.inventory" "$split" "${remaining[@]}" --prefix
python3 -m "$study.novel" "$split" "${complete[@]}"
python3 -m "$study.novel" "$split" "${remaining[@]}" --prefix
python3 -m "$study.replay" "$split" "${complete[@]}" "${remaining[@]}"
python3 -m "$study.letters" "$split" "${complete[@]}" "${remaining[@]}"
```

The inventories can run one ledger at a time. Their seals bind each exposure
table to the exact reply file. The replay streams the entire training text in
each source. It also searches projections consisting solely of alphabetic
tokens. The verification can use substantial file cache. Keep it separate from
other large scans. Both direct and projected matches are exact comparisons. See
the [eligibility and measurement notes](protocol.md).

## Change the visible paragraph

These conditional questions must come after the original responses. The
eligibility test uses the reference row. In each study the writer receives only
a new set of opaque request numbers and ordinary paragraphs.

```bash
python3 -m "$study.move.probes" "$split"
python3 -m "$study.move.issue" "$split"
python3 -m "$study.move.issue" "$split" --breadth
python3 -m "$study.move.score" "$split" --breadth

python3 -m "$study.move.competition" "$split"
python3 -m "$study.move.issue" "$split" --competition
python3 -m "$study.move.issue" "$split" --competition --breadth
python3 -m "$study.move.compare" "$split"

python3 -m "$study.move.two" "$split"
python3 -m "$study.move.issue" "$split" --two --breadth
python3 -m "$study.move.both" "$split"
```

The original comparison holds the `shared`, `donor`, `repeated` and `wider`
success screen fixed across writers. The two-replacement comparison uses
`shared`, `repeated` and `wider` since it has only the supplementary batch. The
[designs](move/) explain which questions are paired.

## Continue from the writer's own words

```bash
python3 -m "$study.resume.score" "$split"
python3 -m "$study.resume.score" "$split" --batch selected
python3 -m "$study.resume.diagnose" "$split"
python3 -m "$study.resume.live" "$split" issue
python3 -m "$study.resume.live" "$split" score
```

See the [reasoning about fixed and changed choices](resume/mechanism.md). The
all-page calculation uses complete sealed ledgers and can stop at the first
disagreement. The live sample writes the continuation even after mistakes. For
the separate assessments by readers use the [reading protocol](reading/run.md).

## Published count sheets and software tests

Check the Markdown table values directly against the included tab-separated
counts without any corpus access. A separate [arithmetic check](consistency.py)
compares totals across disjoint groups, gains and losses, and independently
computed measurements on the same pages.

```bash
python3 -m "$study.report" "$split"
python3 -m "$study.consistency" "$split"
```

For example, `new_both_two_up` also counts exactly the continuations of at least
two remaining tokens missing from all sources. If the full row had occurred in a
source, that occurrence would also supply its suffix. In the other direction, a
familiar ending can still follow a new beginning.

After a full reproduction, compare both the intermediate aggregates and the
final count sheets. Regenerate into the ignored directory to leave the published
files untouched.

```bash
sha256sum -c "$source/counts/$split.sha256"
python3 -m "$study.report" "$split" --write --directory "$checks/published"
cmp "$source/counts/$split.tsv" "$checks/published/$split.tsv"
python3 -m unittest \
    "$study.test_exposure" "$study.test_scoring" "$study.test_secondary" "$study.test_pipeline" \
    "$study.move.test_move" "$study.move.test_two" "$study.resume.test_path"
```

The small debugging run uses `--pilot` on preparation, prompt release, controls,
inventories, the writer, placement and re-reading studies. It uses 75,000
training and 1,000 development article positions. Its exposure check covers only
those first paragraphs, so its counts cannot be combined with the complete
trial.

The synthetic tests also exercise decisions that may be rare on either large
partition.

- [Exposure tests](test_exposure.py) enumerate 9,330 possible token sequences in
  each of two tiny sources, including missing spellings, repeated words, Unicode
  case folding and attempts to cross a boundary. The direct scanner also checks
  340 possible alphabetic projections and rejects planted wrong positions,
  omissions and counts.
- [Continuation tests](resume/test_path.py) enumerate 1,296 small ledgers of
  possible answers at four cuts. They compare actual word-by-word or
  interval-by-interval writing to the first-disagreement calculation and compare
  the retrospective bound with enumerating every reachable cut.
- [Single](move/test_move.py) and [double](move/test_two.py) changes check equal
  inventories, reversed order, movement of following positions and the
  difference between two successful single changes and one successful joint
  answer.
