# Resume after 16:20 UTC

Revision test released for frozen studies. Hold heavy reads until 16:20 UTC. No
process or child remains active. All 77 tests passed. Original, offsets and
witnesses manifests intact. Development and dictionary findings recorded.

Prepared test requests (24,598), quartets (503 strict), both blind panels and
audits, offsets positions. All 80 fresh sessions returned valid ballots, zero
reissues. Parser confirmed 896 primary and 1,324 offsets votes. No joining to
labels yet. Preserve packets. Never regenerate them during scoring.

From repository root:

```sh
m=ai.training.revisions.meaning
d=ai/training/revisions/meaning
q=tmp/symbols/revisions/meaning
sha256sum --quiet -c "$q/primary.issued" "$q/offsets/secondary.issued"
for f in . offsets; do LC_ALL=C sort "$q/$f/ballots.work" > "$d/$f/ballots.txt"; done
python3 -m "$m.requests" test write
for t in witnesses.record witnesses.pairs assign contexts; do python3 -m "$m.$t" test; done
python3 -m "$m.transfer" predict test
```

Hash forecasts before joining. Then follow [reproduce](reproduce.md) for replay,
review, labels and scoring (dev displays first), plus
[boundary](offsets/README.md) score and readings. Run recheck.destinations issue
then compare on $q and check_training links, usage, choices serially. Copy
aggregate results to respective directories. Update READMEs. Full test outcomes
and training audit are pending.
