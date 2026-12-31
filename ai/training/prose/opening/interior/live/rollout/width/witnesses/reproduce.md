# Reproducing the lower-ranked comparison

Use the [first audit](../reproduce.md), [intervention](../../exit/README.md) and
[training indexes](../../../../../../files.md). Use Python 3.14 and C++20 on a
little-endian system from the repository root. The [plan](plan.md) requires 500
or more development openings with unresolved Pair support for this extra scan.

```bash
set -e
a=ai/training/prose/opening/interior/live/rollout/width/witnesses
t=tmp/symbols/prose/opening/interior/live/rollout/width/witnesses
m=ai.training.prose.opening.interior.live.rollout.width.witnesses
sha256sum -c "$a/plan.sha256"
sha256sum -c "$a/before.sha256"
python3 -m unittest "$m.test_witnesses"
mkdir -p "$t"
for s in dev test
do
    python3 -m "$m.run" "$s" > "$t/$s-write.txt"
    sha256sum "$t/$s.table" > "$t/$s.frozen"
    python3 -m "$m.audit" "$s" > "$t/$s-audit.txt"
    python3 -m "$m.replay" "$s" > "$t/$s-replay.txt"
    python3 -m "$m.report" "$s" > "$t/$s-report.txt"
    sha256sum -c "$t/$s.frozen"
    for stage in write audit replay report
    do
        cmp "$a/$s-$stage.txt" "$t/$s-$stage.txt"
    done
    sha256sum -c "$a/$s.sha256"
done
```

## Separate the lookup and evaluation

- [Lookup](all.cpp) joins the ending of width W to the chosen prefix of length
  k. Select the shortest matching list for any contiguous triple in these
  positions. Verify each full match and count the sites supplying each next word
  or End. A site can count as outside only if its entire article is absent from
  all retained alignments at the original cut. The binary table records
  seventeen unsigned four-byte fields per double tie. First comes the request
  number, followed by eight fields each for Pair and for the longest common
  prefix. These are pairs of counts over all sites and outside sites. The pairs
  give support for the prefix, for its extension by one position of G, for all
  of G and for extending by the alternative next position in the earliest
  surviving D offer. Use all zeros at k = 0 and k = 6.
- [Audit](audit.py) takes every 503rd opening starting from the first. Include
  the first twelve for each combination of Pair's earlier evidence class and the
  new result, where available. Count the original W matches by the final triple
  alone, then check the continuations in Python. The [tests](test_witnesses.py)
  change the hidden words, check impossible support claims, include a proposed
  End at each disputed position and verify the training-only
  [live reader](live.py).
- [Replay](replay.py) takes the first two cases for each k, resolved class and
  initial method, where available. Generate continuations from the visible
  prompts through 24 steps or an earlier End. Compare staying, reopening and
  requiring outside support. Verify against the exact run counted by traversing
  only the requests reached before the first error.
- [Evaluation](report.py) checks that every reached prefix is supported on the
  measured number of literal sites at width W+k. At a real next position equal
  to G or to the alternative word of D, the recorded count must also equal the
  number of sites preserving the full width W+k+1. Recheck every fixed
  intervention at all three horizons against the
  [earlier comparison](../../exit/README.md) for all, first, shared-text screen,
  unseen reply and k groups.

## Reading the report

Panel counts include all partial agreements, the subset with six ordinary
positions available, distinct articles, positions reached correctly through k,
those reached with a real next word, G offers proposing End at k+1, and counts
with support from any and outside sites for k+1 and the whole offer.

Panels named `leader`, `column`, `absent` and `unknown` use the
[first audit](../README.md). The new classes `outside`, `retained` and `none`
distinguish a witness outside the alignment articles, support only within these
articles and complete absence. There are panels on the intersections of the two
classifications.

Each method row gives the number of opportunities assigned to keep G even if an
earlier position turns out wrong, exact through k+1 and k+2 including an earlier
End, then exact six real positions. The following four fields for each horizon
give gains and losses against always asking the opening by column at k+1 and
numbers of articles with a net gain or loss. `fresh` asks Pair or the longest
common prefix rule again. `majority` requires a strict majority among outside
sites supplying the prefix. `full_outside` requires one such site with all of G.
