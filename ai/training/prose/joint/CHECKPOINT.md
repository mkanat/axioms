# Joint prose writing checkpoint

The full development workspace under `tmp/symbols/prose/joint/` contains
`dev.rows`, `dev.primary`, the six issued ledgers, the rule and follow-up
tables, and the paired recount. The development log records 34,488,176 cuts and
3,893,437 aligned cuts. Keep the [selected constants](selected.hpp) and
[checksums](selected.sha256) with the [selection record](selection.md).

## Primary combined dependency

With the shared corpus, index and One literal ledger ready for the test split,
these are the commands that supply `test.next` and `test.six` to the
[combined writer](../combined/input.hpp). The publisher also issues each
component ledger. The [full reproduction](reproduce.md) gives the additional
observations, original and gap emits, verification, test judging and follow-up
commands.

```sh
python3 -m ai.training.prose.joint.run write test --threads 2
python3 -m ai.training.prose.joint.gap.run write test --workers 2
python3 -m ai.training.prose.joint.publish issue test
```

## Follow-ups

- [Gap](gap/) has full development forecasts, widths, column and whole
  assignments and checked change tables in `gap/dev/`. The
  [independent replay](gap/check/) records a complete pilot check and a
  development sample. Its commands include the policy, challenge, bounds and
  score checks.
- [Carry](carry/) has pilot rows, witnesses, coverage, pair counts and events in
  `carry/pilot/`. [Position and third-mark checks](carry/check/plan.md) have
  pilot outputs under `carry/check/`. Full carry follows confirmed whole
  transfers from [exchange](exchange/), with separate write and report steps.
- [Alternatives](alternatives/) has pilot witness and outcome tables for
  five-position and entire openings. The full comparisons follow joint issuance
  and follow-up on each split. The [independent checker](alternatives/check/)
  gives the pilot and full distinct-context commands.
- [Slot](slot/) has pilot outputs and [independent verification](slot/check/).
  The full sequence in
  [reproduction](reproduce.md#transfer-and-repeated-writing) runs survey, write,
  pairing write, report, shared check and pairing report.
- The [verification checkpoint](check/checkpoint.md) gives the fixed cells and
  nearest confirmations and the repeatable development diagnostics. It needs
  primary rows, replies and review page tables. The stronger comparison also
  needs the selected literal and combined reply files. Pilot and development
  artifacts are under `check/`.
