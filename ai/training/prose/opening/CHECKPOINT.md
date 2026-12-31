# Resume after separate releases

No running jobs. All development frozen in [ready.sha256](ready.sha256). The
[43 tests and digest checks](reproduce.md#check-the-code-and-small-examples-without-the-corpus)
passed. Preserve the original display checksum as documented.

## Wikipedia release

Use Bash from repository root with prepared training frames/sites and test
paragraphs. After writing, announce `test.votes` and `test.ties` to interior.
Wait for test.one and test.three before combining. Announce `test.primary` and
`test.column` to parent, interior and overlap. Wait for overlap test.rows/six
before scoring. Need earlier test.ids and original Parquet.

```bash
set -e
d=tmp/symbols/prose/opening
m=ai.training.prose.opening
opening_stage(){ python3 -m "$m.$1" "${@:2}"; }
opening_stage run select test
opening_stage run write test --workers 1
opening_stage run combine test
opening_stage run forecast test --scaled --workers 1
opening_stage score test >"$d/test.total"
opening_stage score test --scaled >"$d/test.scaled.total"
opening_stage compare test
opening_stage audit test >"$d/test.check"
opening_stage offsets test
opening_stage reference.events test
opening_stage reference.questions test
opening_stage reference.run train test
opening_stage reference.run write test
opening_stage reference.audit test >"$d/reference/test/check"
opening_stage reference.assess test
uv run --offline --no-project --with duckdb==1.4.4 python -m "$m.reference.displays" test
for v in endings.proposals endings.score families.measure following.run following.score following.again following.replay following.carry.write following.carry.score
do opening_stage "$v" test; done
opening_stage books.run wiki test
```

## Separate PG-19 release

Use [book commands](books/reproduce.md#full-runs) with prose_books training
index, then literal and overlap ledgers. Await each split's authorization.
Mirror compact reports in each study's `results/` as on development.
`$d/tables.py` and `$d/more.py` summarize copied results.

```bash
opening_stage books.run train train
for s in dev test
do
    for v in vote combine score
    do opening_stage books.run "$v" "$s"; done
done
```
