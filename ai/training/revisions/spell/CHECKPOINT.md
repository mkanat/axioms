# Character study checkpoint

At 16:07 UTC the revision test is authorized, unopened here. The shared I/O hold
runs until 16:20 UTC. No jobs or readers active. All training and development
work is saved, checked and staged by parent. The freeze digest is
a84ae6cd2e9a3b94a021edc600f1f18bea555dae130ad009d575473460c3cec3. See
[development](development.md) for outcomes and [plan](plan.md) for primary
checks. Follow [reproduction](reproduce.md) with the existing training tables.

```sh
p=ai/training/revisions/spell
m=ai.training.revisions.spell
d=tmp/symbols/revisions/spell
sha256sum -c --quiet "$p/before.sha256"
for s in leads pairs; do python3 -m "$m.produce" test "$s"; done
python3 -m "$m.examples" test
```

The registered blind reading requires two independent readers shown only
judge.md and $d/test.pairs/cards.tsv. Store codes at $p/results/reader-a.tsv and
reader-b.tsv. If unavailable, flag this omission. The frozen publisher expects
their summaries.

```sh
python3 -m "$m.examples" test --labels "$p/results/reader-a.tsv" "$p/results/reader-b.tsv"
for s in leads pairs; do
    python3 -m "$m.score" test "$s"
    python3 -m "$m.replay" test "$s"
    python3 -m "$m.validate" test "$s" --every-cut
done
python3 -m "$m.publish" test
python3 "$d/for_report.py" test
```

The final scratch helper verifies unconditional differences and summarizes
planned contrasts. Write held-out results in README. Never pool cohorts.
