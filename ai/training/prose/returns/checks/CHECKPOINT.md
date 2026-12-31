# Return audit handoff

Pilot, 2023 introductions and full 2026 development are complete. All six
protocol manifests verified after resumption. The test is unopened. The
[results](README.md) include 43,344,984 checked development replies and complete
agreement on support. The [follow-up](witnesses/) gained 101 and lost 16 exact
sixes absent from both training and the opening. All 29 unit tests passed.

Wait for shared test release. Require the prepared test prose, overlap, literal
and return files for One and Three, including parent emit and measure reports,
plus the parent support whole and column files. Keep existing development logs.
Run from the repository root in Bash. The commands below extract only the three
frozen function definitions from [reproduce.md](reproduce.md).

```bash
set -e -o pipefail
p=ai/training/prose/returns/checks
w=tmp/symbols/prose/returns/checks
checks=ai.training.prose.returns.checks
source <(sed -n '/^[a-z]*_returns_check() {$/,/^}$/p' "$p/reproduce.md")
sha256sum -c "$p/frozen.sha256"
issue_returns_check full test test
support_returns_check full test test
sha256sum "$w/full.test."{group,reverse} "$w/witnesses/full.test."{whole,column,counts} > "$w/test.sha256"
cat "$w/test.sha256" >> "$p/issued.sha256"
sha256sum -c "$p/issued.sha256"
count_returns_check full test test
python3 -m "$checks.publish" --through test --output "$p/results"
```

Append hashes once, before scoring. Allow roughly 30 minutes. Update both
READMEs with the test comparisons. Preserve all frozen sources.
