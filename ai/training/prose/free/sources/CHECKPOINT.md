# Source checks

Code and plans are frozen before full development. All ten unit tests passed.
Pilot reproduced 11,688 drafts including author controls. Independent direct
search checked 74,582 prefixes and 106,734 saved witnesses over 3,602 distinct
per-opening sequences. Parent outcomes reconciled. Seven exact fresh starts
reconciled across both pilot ledgers. Pilot tables remain under
`tmp/symbols/prose/free/sources/pilot/`.

**No full results counted yet. Test unopened.** Development panels are sealed.
Observe the shared resource schedule. From repository root use the following
commands for development. Change `split=dev` to `split=test` only after release.

```sh
sha256sum -c ai/training/prose/free/sources/before.sha256
python3 -B -m unittest ai.training.prose.free.sources.test_sources
split=dev
python3 -B -m ai.training.prose.free.sources.run "$split" --publish
python3 -B -m ai.training.prose.free.sources.audit "$split" --outcomes
python3 -B -m ai.training.prose.free.sources.restart "$split" --publish
```

Requires the literal catalog, One and overlap records, combined decisions,
returns, all three sealed free panels and free.score outcomes. Restart needs
combined/checks and combined/chains events for this split. Notify reading when
`tmp/symbols/prose/free/sources/$split/flags.tsv` exists.

Complete README with results and credited examples. For development candidates
run `PYTHONPATH=. python3 -B tmp/symbols/prose/free/sources/examples.py`. Use
`python3 -B -m ai.training.prose.free.sources.show dev move NUMBER` for revision
credits. See [table guide](tables.md) and [plans](plan.md).
