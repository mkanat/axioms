# Movement checkpoint at 16:07 UTC

Source `ai/training/revisions/movement`. Scratch
`w=tmp/symbols/revisions/movement`. Set `m=ai.training.revisions.movement`.
Verified frozen `before.sha256`, `training.sha256` and `development.sha256`.
Training and development complete. No processes running. Eight test inputs and
predictions sealed under `$w/full/{leads,pairs}` with `$w/prewidth.sha256`.
62,581 openings, 318,821 paired rows, 42,035 eligible page orders. **No outcomes
scored yet.**

At 16:22 UTC or later, when memory full avg10 below 5% and IO some below 25%,
finish two width passes, checking pressure between them. Registered
`links/test.txt` authorized, separate `prose/test/` closed.

```sh
python3 -m "$m.neighbor.scope" issue old --split test
python3 -m "$m.neighbor.scope" issue prose --split test
sha256sum --check --quiet "$w/prewidth.sha256"
python3 -m "$m.collect" hash --split test >ai/training/revisions/movement/issued.sha256
```

Continue [run.md](run.md) from novelty request with `s=test`. Coordinate 29 GB
sequential training scan with revision_data. Follow all scoring commands. Reader
packets require four fresh isolated agents per [reading.md](reading.md),
currently prohibited by parent. If skipped, omit `--panel` and disclose missing
ratings. Publish `collect tables --split test --output "$here/results"`.
Generate narrative tables via
`python3 "$w/tables_extra.py" "$here/results" test "$w/formatted_test"`.
Examples via `PYTHONPATH=. python3 "$w/stories.py" leads test` and likewise
pairs. Read `$w/full/leads/test.stories` and use `replay`. Write README and link
index. No commits by child.
