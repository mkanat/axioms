# Partner handoff

Development is complete. Both manifests pass. Test remains closed until the
joint release. From repository root use Python 3.12+, g++ with C++20 and a
little-endian machine. Keep the shared training index, train pages and letters,
and existing [partner observations](reproduce.md). If missing, run
`python3 -m ai.training.prose.partners.run observe` once.

Require the [common test files](../files.md), sealed literal `test.one`,
`test.three` and `test.three.witnesses`. After release run in Bash.

```bash
set -e
p=ai/training/prose/partners
w=tmp/symbols/prose/partners
sha256sum -c "$p/freeze.sha256"
partner_step() {
  local module="$1"
  shift
  python3 -m "ai.training.prose.partners.$module" "$@"
}
partner_step run collect test
for cap in 32 8 16; do partner_step run write test --cap "$cap"; done
for m in ledger ties exchange agreement matched rejoin; do partner_step "$m" test; done
```

Primary `$w/test.agreement` and subset `test.unseen` are sparse changes to
`one_col`. Also send `test.slot`, `test.replies`, `test.novel` and
`test.exchange` to the common overlap scorer. All six use that fallback.

Once overlap `test.rows` and `test.six` are sealed, continue in that shell.

```bash
for cap in 32 8 16; do
  for m in audit evaluate agreement_score; do partner_step "$m" test --cap "$cap"; done
done
partner_step audit test --reader
for m in issued independent reuse tie_scores growth exchange_score agreement_reader matched_check matched_score rejoin_check rejoin_score; do
  partner_step "$m" test
done
cp "$w"/test.*.tsv "$p/results/"
partner_step verify test
```

Update README with [frozen comparisons](freeze.md) using the
[field guide](followup.md). Preserve development tables and manifests.
