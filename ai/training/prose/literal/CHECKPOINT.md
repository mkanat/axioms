# Literal handoff

Test remains unopened. All 34,488,176 development cuts, primary verification,
choice freeze, exchanges and tie changes are complete. The additional
development check awaits the agreed I/O window. From repository root, use Python
3.12+, g++ C++20, Linux and the existing full training index, catalog, training
pages, development ledgers and frozen `selected.hpp`.

```sh
s=ai/training/prose/literal
d=tmp/symbols/prose/literal
p=ai.training.prose.literal
python3 -m "$p.check_short" dev
sha256sum "$d/dev.changes" "$s/results/dev.changes.tsv" "$s/check_short.sha256" > "$s/dev-changes.sha256"
```

After authorization and shared `python3 -m ai.training.prose.prepare test`, run
these in order. Reserve 6 GiB private memory plus shared index pages. Announce
`$d/test.one`, `test.three` and both `.witnesses` files immediately after the
first command for all downstream writers.

```sh
python3 -m "$p.staged" test
python3 -m "$p.staged" test --confirm
python3 -m "$p.ties" test
python3 -m "$p.strong" test
python3 -m "$p.short" test
```

This adds `.extra`, `.ties` and sparse `.strong_next`, `.short_next` against
`one_col` and `.strong_six`, `.short_six` against `one`. Never freeze again.
After shared `python3 -m ai.training.prose.overlap.run test` provides `.rows`
and `.six`, run under Bash.

```sh
for step in widths sample compare repeated check_exchange tie_changes check_short
do
  python3 -m "$p.$step" test || exit 1
done
cp "$d"/test.*.tsv "$s/results/"
sha256sum "$s"/results/test.*.tsv "$d"/test.{one,three,one.witnesses,three.witnesses,extra,ties,strong_next,strong_six,short_next,short_six,changes} > "$s/test.sha256"
```

Report both frozen winners and primary contrasts on all and clear cuts. See
[replay notes](reproduce.md).
