# Continuation checkpoint

Frozen `before.sha256` verified before official release. Training and
development archived. Held-out 62,581 leads, 32,863 unchanged. All 44 replies
and 99,159 free prompts sealed before scoring at 16:04:03 UTC. Decision manifest
SHA-256 `73899c94bc9c9666c30c3be321fdfe9511135b0c32b58463dacd0dcf17c91c99`.

Provisional test counts from `scores.tsv` and `draft_pairs.tsv`. Exact six
2,286,730 versus base 2,272,613 of 2,893,885. At eligible cuts 23,385 versus
9,268 of 117,583. First visible difference 6,205 versus 2,852 of 28,088. Next
column 2,932,077 versus 2,930,118 of 3,268,441. Free twelve at first visible
difference 4,375 versus 1,870 of 26,171. First ballot alone 4,341, straight
continuation 4,364. Most benefit comes from the initial placement.

Score completed at 16:07 UTC. The independent audit, decision hashes and 23,938
consistency checks passed. The [reserved results](test.md) and compact tables
are saved. The [external comparison](results/test/external.tsv) is complete with
the shared prose and overlap data. Masked readers never launched, see
`reading.md` if resumed.

```bash
w=tmp/symbols/revisions/continuation
d=ai/training/revisions/continuation
m=ai.training.revisions.continuation
tail "$w/usage.log"
python3 -m "$m.audit" --split test
python3 -m "$m.run" external --split test
(cd "$w/test" && sha256sum -c decisions.sha256)
(cd "$w/dev" && sha256sum -c decisions.sha256)
python3 "$w/check_totals.py" test
python3 "$w/outline.py" test main effect drafts given changes returned exposure ideas
mkdir -p "$d/results/test"
cp "$w/test"/{input,decisions.sha256,results/*.tsv} "$d/results/test/"
```

Update README with results. Scratch helpers above read aggregate tables.
`examples.md` has constructed cases only. `reproduce.md` documents reopening
attributed examples. Parent handles Git.
