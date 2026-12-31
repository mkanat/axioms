# Independent verification checkpoint

On December 31, 2026 the [replay](README.md) passed on the small pilot. It
checked 924,865 training positions, 1,277 candidates, 1,144 force trials and
1,063 disjoint interval ballots. All 1,294 summary rows, 14 disagreement cases
and 122 draft steps matched. The three selected openings also matched the 30
draft outcomes and 40 paired rows. The earlier comparison that treated Exact as
active only on a change would have failed on the pilot. The corrected writer
stores the acceptance bits in the 220th integer of each interval record.

No verifier is running. The full development and test checks remain pending.
This verification pass opened neither full partition. It needs the training
index, the literal One, Three and tie ledgers, the ordinary component exchanges,
the overlap rows and the completed force and vary files for the chosen split.
The optional draft pass needs the steps, drafts and both scoring tables.

From the repository root the pilot commands are

```sh
out=tmp/symbols/prose/free/echo/force/verify
sha256sum --check --quiet "$out/frozen.sha256"
python3 -m ai.training.prose.free.echo.force.verify pilot
python3 -m ai.training.prose.free.echo.force.verify pilot --phase drafts
```

The pilot output is in `$out/pilot.jsonl`. Once the original development
decisions are issued and each corresponding phase is available, run

```sh
python3 -m ai.training.prose.free.echo.force.verify dev --phase choices
python3 -m ai.training.prose.free.echo.force.verify dev --phase scores
python3 -m ai.training.prose.free.echo.force.verify dev --phase drafts
```

Use `test` in place of `dev` only after its separate release and issuance. The
fixed selection and the pressure limits are in the [replay notes](README.md).
