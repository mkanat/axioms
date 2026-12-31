# Overlap handoff

No running jobs. The 2026 test partition is closed. Development is complete
through reply assembly. Joint and Mobility findings are preliminary until the
audits below publish their linked tables. No changes to predictions are needed.

## Finish development

After 16:20 UTC, keep the existing training index, development streams, literal,
history, combined and all reply ledgers plus intermediate overlap binaries.
These local scripts run in dependency order with pressure limits. A guard exit
of 75 means retry that stage when pressure clears.

```bash
d=tmp/symbols/prose/overlap
for step in joint-check publish-joint depth-run depth-check publish-depth equal-run postings direct-run publish-equal; do
  bash "$d/shared.sh" "$d/$step.sh" || break
done
python3 -m unittest ai.training.prose.overlap.test_reports
```

Inspect `$d/replies/joint/{depth,mobility/equal}/dev.{report,examples}` and
summarize the results in the respective READMEs. Published tables live under
each study's `results/`. All underlying commands are in those READMEs.

## Test only after explicit release

From the repository root require Python 3.12+, g++ with C++20,
`tmp/symbols/links/index/{text,starts}`, prepared
`prose/test/{text,starts,pages}` and source paragraphs. Run the primary checks
first.

```bash
m=ai.training.prose.overlap
python3 -m "$m.run" test
python3 -m "$m.audit" test
```

This publishes `tmp/symbols/prose/overlap/test.{rows,six,starts}` for the shared
scorer. After `prose/literal/test.one` is sealed, verify widths and count known
pieces.

```bash
python3 -m "$m.audit" test --literal
python3 -m "$m.pieces" test
```

Keep stdout for test reports. Additional writer studies need their own sealed
test ledgers and separate authorization.
