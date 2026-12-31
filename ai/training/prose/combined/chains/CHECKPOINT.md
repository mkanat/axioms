# Continuation checkpoint

All protocols hashed before expanded development. Test remains closed. The
original development pass and [results narrative](development.md) cover
34,488,176 openings. Combined whole stride six recovered 1,208,880 twelves vs
1,178,845 direct, with 6,055 vs five absent as a unit. Expanded pilot passed
75,452 independent searches and 1,440 free drafts including 6,606 on-path
checks. Eight synthetic tests passed. Latest additions extend paired ending and
short switch counts, verified on pilot.

Run expanded development after 16:20 UTC. Use [inputs](reproduce.md) including
both primary and agreement next/six ledgers, primary prior and decisions,
literal, history, overlap, complete index and live choices. Use one core. Before
releasing test freeze code, confirm development checks and prepare the same
inputs for test. Run the following from repository root with `part=dev` first,
then `part=test` **only after release**.

```sh
part=dev
d=ai.training.prose.combined.chains
python3 -m unittest "$d.test_chains" "$d.test_pieces" "$d.test_interval"
for m in run verify audit pieces interval live publish
do
  python3 -m "$d.$m" "$part" --corroborate || break
done
sha256sum -c "ai/training/prose/combined/chains/results/$part/checks.sha256"
python3 -m "$d.examples" "$part" --corroborate
```

`run` projects original `runs.tsv` and `events.tsv` into
`tmp/symbols/prose/combined/chains/$part/` for checks, paths and free sources.
Expanded private files go under `chains/agreement/$part/`. `publish` copies
aggregates to `results/$part/`. Add expanded observations to development and
held-out results to README. Point free draft link at `../../free/plan.md` if its
README remains absent.
