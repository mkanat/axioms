# Repeating the supplementary writing comparison

Check the [scope](plan.md) and complete the
[main forecasts](../../../reproduce.md) through their issue manifests. Prepare
the [uniform passage selections](../../reproduce.md) in the two discovery
directions. The following commands use the repository root, Python 3.12 or later
and a C++20 compiler.

```sh
U=ai/training/editions/unpaired
D=$U/align/uniform/write
M=ai.training.editions.unpaired.align.uniform.write
A=tmp/symbols/editions/unpaired/align
sha256sum --quiet -c "$D/before.sha256" "$U/before.sha256" "$U/core.sha256"
sha256sum --quiet -c "$U/align/before.sha256" "$U/write/before.sha256"
python3 -m unittest "$M.test_write"
for pair in bbe-ylt one-two
do
    python3 -m "$M.issue" "$pair"
done
sha256sum -c "$D/issued.sha256"
```

The [issue step](issue.py) works entirely under the alignment study's temporary
directory. It reuses the original request files in place. Inside
`$A/<pair>/write/` each orientation has its own `pairs/`, `slots/` and
`ledgers/` subdirectories. The per-direction `forecasts.sha256` records the
shared requests, the thirteen extra training files and the corresponding
complete forecast files. The `issued.sha256` in the parent directory records
both manifests.

```sh
for pair in bbe-ylt one-two
do
    python3 -m "$M.measure" "$pair"
    for kind in totals paired
    do
        cmp "$A/$pair/write/$kind.tsv" "$D/results/$pair.$kind.tsv"
    done
done
```

The [comparison](measure.py) checks the new and reused files against their
digests before reading the evaluation records. It uses the original
[coverage checks and panel definitions](../../../write/interface.md) and
[comparison rules](../../../report.py). Each totals table gives a denominator
row called `available` for each direction and their pooled group. A method name
alone uses Strong. A suffix names one of the six other writers on the uniform
second trials. `main_` denotes a selection from the original study, `quota_` a
common-size sample. The paired table gives the gains and losses of the first
named selection against the second on the same openings. `different` counts all
changed replies at the measured length when the focus is the uniform second
selection. For other contrasts it contains a dash.
