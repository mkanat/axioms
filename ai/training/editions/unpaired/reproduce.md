# Reproduce discovery and writing together

Use Python 3.12 or later, g++ with C++20 and the shell commands below from the
repository root. The experiments use the standard libraries. Generated corpora,
training files and ledgers live under `tmp/symbols/editions/unpaired/`.
Re-running a command replaces its previous output there.

## Check the procedure without the books

This test builds a tiny invented vocabulary. Two early passages put one spelling
opposite another. A third passage can be recognized by the resulting link. It
supplies the second vote for a different exchange. The writer needs that second
vote to make a new request come out right. The test removes the original link,
rebuilds the writer, and repeats after replacing the one lost training pair. It
also exercises all the controlled comparisons in both directions.

```sh
python3 -m unittest ai.training.editions.unpaired.test_pipeline
```

Here is the rest of the setup for the real collections. Check the
[plan](plan.md) and each part of the [joint manifest](before.sha256). The
digests identify files for replay. They cannot establish when anyone read them.
The [older editions](../../corpus/editions/) and the
[fresh additions](../../corpus/editions/fresh/) have separate source checks,
notices and preparation commands. Complete those preparations first.

```sh
set -e
p=ai/training/editions/unpaired
m=ai.training.editions.unpaired
d=tmp/symbols/editions/unpaired
c=$d/cohort
sha256sum --quiet -c "$p/before.sha256" "$p/core.sha256" "$p/repairs.sha256"
for part in align write checks parts; do
  sha256sum --quiet -c "$p/$part/before.sha256"
done
sha256sum --quiet -c "$p/write/resume/before.sha256"
sha256sum --quiet -c ai/training/corpus/editions/prepared.sha256
sha256sum --quiet -c ai/training/corpus/editions/fresh/prepared.sha256
python3 -m unittest "$m.test_cohort" "$m.test_intervene" "$m.test_repairs"
```

## Run the pilot

Start with the original BBE and YLT collections. [Preparation](prepare.py) reads
the two training editions into independent files, runs all discovery conditions
and records the anonymous results. It then constructs five editorial controls
and the development requests. The same steps can be run individually with the
[cohort](cohort.py), [discovery](align/run.py),
[anonymous controls](controls.py), [editorial controls](references.py) and
[requests](prompts.py) programs.

```sh
python3 -m "$m.prepare" pilot
cmp "$p/results/pilot.discovered.sha256" "$c/pilot.discovered.sha256"
for key in bbe-ylt ylt-bbe; do
  python3 -m "$m.write.run" "$key"
done
python3 -m "$m.seal" issued pilot > "$c/pilot.issued.sha256"
cmp "$p/results/pilot.issued.sha256" "$c/pilot.issued.sha256"
for key in bbe-ylt ylt-bbe; do
  python3 -m "$m.write.score" "$key"
done
for module in recovery transfer report repairs; do
  python3 -m "$m.$module" pilot
done
python3 -m "$m.intervene" bbe-ylt
```

## Run the two new editions and their comparisons

The complete test has five independent searches and ten writing directions. The
optional `--jobs` argument to preparation allows several searches at once. Each
writer runs in its own process with the [same interface](write/interface.md).
The [verification program](seal.py) rechecks all training files, requests and
issued replies against the manifests recorded at generation. The later scoring
files belong to a separate step.

```sh
keys="one-two two-one bbe-one one-bbe bbe-two two-bbe ylt-one one-ylt ylt-two two-ylt"
python3 -m "$m.prepare" test
cmp "$p/results/test.discovered.sha256" "$c/test.discovered.sha256"
for key in $keys; do
  python3 -m "$m.write.run" "$key"
done
python3 -m "$m.seal" issued test > "$c/test.issued.sha256"
cmp "$p/results/test.issued.sha256" "$c/test.issued.sha256"
for key in $keys; do
  python3 -m "$m.write.score" "$key"
done
for module in recovery transfer report repairs; do
  python3 -m "$m.$module" test
done
for trace in "$p"/results/*.trace.txt; do
  file=$(basename "$trace")
  if [ "$file" != bbe-ylt.trace.txt ]; then
    python3 -m "$m.intervene" "${file%.trace.txt}"
  fi
done
for result in "$p"/results/*; do
  cmp "$result" "$c/$(basename "$result")"
done
```

## Follow one result

Each writing direction under the cohort directory has `requests.tsv`, its
scoring-only `positions.tsv` and `evaluation.tsv`, a `pairs/` folder for
training texts and `slots/` for the independent row indices. Each discovery
direction also has `left.txt`, `right.txt` and `align/`. All offsets start at
zero. Addresses use one-based chapter and verse numbers.

For example, the proposal at a given line of `one-two/align/second.ids` refers
to two independently ordered rows. The text at the same line of
`one-two/pairs/second.tsv` is their entire contribution to training. Reverse
writing reads those pairs in a different order. See the
[writer's interface](write/interface.md) for the forecast files, full scores by
book and paired changes.

The [compact tables](results/) provide the following views.

- **Pairings** counts proposals, distinct endpoints and correct assignments.
  `distinct` counts true pairs unambiguous on both ends, `ambiguous` counts
  proposed pairs with any repeated endpoint wording, and `hits` requires a
  correct, unambiguous assignment. `possible` allows exact wording matches up to
  their editorial multiplicities. The book and chapter counts concern
  unambiguous mistakes.
- **Coverage** counts how many true pairs were missed and how often either
  endpoint was used elsewhere. The groups give the number of shared uncommon
  spellings. `many` means at least two. **Changes** classifies gained and lost
  proposals by [cause](align/plan.md). Columns after `hits` restrict those
  correct assignments. `few` means fewer than two shared uncommon spellings,
  `none` means zero. `changed` and `distant` require new links on the revised
  path, with the latter requiring different spellings under the stricter test.
  `untouched` requires that neither row occurred in any earlier pairing, and
  `untouched_none` also requires zero shared uncommon spellings.
- **Transfer** counts proposed word links whose endpoints appeared in the test
  books (`seen`), each also in places unique to its edition (`exclusive`), then
  at a common address in this exclusive use (`links`). Each such link and
  address gives one observation. Rows count distinct addresses with at least one
  such link. `absent` limits the check to links whose two endpoints never
  appeared together at a true training address.
- **Writing** has exact counts for every method and one `available` row per
  direction or group. An unqualified method name uses Strong. `fresh` pools the
  two new-to-new directions and `mixed` the other eight. **Comparisons** counts
  gains and losses for the first named method against the second. `different`
  counts different replies over the positions scored even when both were wrong.
  It is available for comparisons against Second. Book counts pool the same book
  across all listed directions first.
- **Repairs** crosses exact answers by First, Second and Oracle with eight
  disjoint outcomes under the three different repairs. The
  [column definitions](repairs.md) give examples.
- **Trace** files record attempts, the selected request and the complete
  treatment results. `learned` and `control` report word pairs, support and
  combined exposure. `support` gives examples with alphabetic positions, origin
  and signed offset. `witness` reports supporting training addresses with both
  positions in the full writing texts. Treatment lines give removed and added
  pair counts relative to Second, whether the chosen pair is present, whether
  either endpoint has another assignment, whether the response matched and the
  response itself.

The [additional alignment checks](align/reproduce.md),
[independent audit](checks/reproduce.md) and
[partial collections](parts/reproduce.md) have their own instructions.
