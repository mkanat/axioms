# Independent combined audit

Pilot complete. Development replay, scoring, proposals, consistency and title
requests complete. All 68,976,352 action codes and both reply ledgers match.
Correct fresh sixes reached 7,735 of 89,443 proposals. Correct fresh adjacent
pairs reached 10,566 of 46,821. See [development notes](README.md). Test
unopened.

Use the repository root, Python 3.12+, g++ and shared corpus, all component
decisions, overlap, official combined answers, panels, decisions and chains
events. Keep one worker. Coordinate heavy scans with short_returns and interior,
flanks after 16:31 UTC. Run this for dev first and only after release repeat
with `p=test`.

```sh
d=ai.training.prose.combined.checks
p=dev
s=tmp/symbols/prose/combined/checks/$p
if [ "$p" = test ]
then
  python3 -m "$d.run" "$p" --step replay --step score --step proposals
  python3 -m "$d.consistency" "$p"
  python3 -m "$d.titles" "$p" --step requests
fi
python3 -m "$d.direction" "$p"
python3 -m "$d.run" "$p" --step flanks --step report
for step in manual chains donors bound
do
  python3 -m "$d.$step" "$p"
done
cp "tmp/symbols/prose/returns/shorter/$p.title-probe.bin" "$s/title.matches"
python3 -m "$d.titles" "$p" --step report
```

Coordinate shared title scan after requests with short_returns. If unavailable
replace `cp` by `python3 -m "$d.titles" "$p" --step scan`. Notify free_sources
when `flanks.tsv` exists. Copy aggregate files matching `results/pilot` except
pilot-only logs into `results/$p`, run `python3 -m "$d.accounting" "$p"`, and
summarize remaining results. Preserve frozen sources and manifests.
