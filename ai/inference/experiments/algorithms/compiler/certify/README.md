# Certifying complete individual Entity answers

A compiler can assign one integer to each unordered pair of Entities and use two
integer lookups to answer any individual Entity question **after** checking
completeness. A topological numbering alone can assign different numbers to
pairs with no path between them. Such a difference is safe to use only for
comparisons known to be forced.

Here completeness has the same meaning as
[Space AI's `--complete`](https://github.com/mkanat/space-ai/blob/f2d6e7a/space/validate_words.py).
All decisions are about individual Entities. Every comparison with a common
subject and two other distinct Entities has exactly one possible answer.
Disjoint distances may still be incomparable. Keep the underlying decisions or
the full comparison graph for Collection questions.

## Minimum input and a special case

With $n\ge 3$ Entities, write $m=n(n-1)/2$. Every distance must occur. The
undirected comparison graph on the $m$ distances must be connected. Indeed, any
two distances sharing an Entity must be connected, and disjoint distances can be
joined through a distance that shares an endpoint with each. Each decision adds
at most one undirected edge. Therefore at least $m-1$ individual decisions are
necessary, counting a tie as one decision.

A synthetic chain attains this count. List the pairs $(i,j)$ for $0\le i<j<n$ in
increasing order of $i$. List the $j$ values in descending order when $i$ is
even and ascending order when it is odd. Consecutive pairs share an Entity even
at row boundaries. Supply a preference for the earlier pair or a tie at every
step. Real observations need not admit such an ordering.

[The direct compiler](ordered.cpp) accepts this special input contract. It
checks that the previous second distance equals the next first distance, every
new distance occupies a previously unused slot, and the chain covers every pair.
It increments the rank on a preference and keeps it on a tie. A failed chain
check calls for general compilation. It does not establish incompleteness.

At 6,119 Entities with 18,718,020 integer decisions, every seventeenth one a tie
starting at the first, the median compilation time was **160 ms** over
[16 runs](ordered.csv). The output contained 18,718,021 four-byte ranks (74.87
MB). Peak memory was 361 MiB including the input. Each run replayed all
decisions against the output afterward. The timings exclude generating the
input, converting text to integer identifiers, replay and disk access.

## General records

1. Check that the record includes all $m$ distinct pairs. Merge ties, reject
   strict cycles and assign each group a distinct topological number.
2. If every group except the first has an arrow from its immediate predecessor
   in this order, the entire order is forced. This can also be detected by
   having exactly one available group at every step of Kahn's algorithm.
3. Otherwise, scan groups in topological order. For each member pair $(a,b)$,
   check the previous group seen at $a$ and at $b$, then update both entries in
   a table of $n$ last-seen groups. Skip an absent or identical group.
4. Require a path from each previous group to the current group. Check for a
   direct arrow first. When one is missing, use an exact reachability test. In
   this experiment a backward search prunes predecessors numbered below the
   target. A failed path establishes an open question. If a search exceeds a
   resource limit, leave the component uncertified.
5. Once every adjacent comparison passes, transitivity covers every pair of
   alternatives for each subject. Store the group's number at the unordered
   pair's position in the rank table.

The endpoint scan does the same adjacency checks as sorting each subject's
distances. It reuses the order already computed for the entire graph. Its
additional state for enumerating checks is just $n$ group numbers. Costly path
searches can still dominate. In particular, retain the global-order shortcut for
chains.

### Measurements

[The certification benchmark](certify.cpp) starts with the normalized graph and
a complete list of pairs grouped by topological number. It measures writing the
rank array in memory and then compares two ways of checking it. Both methods use
the same search procedure. All three rows below cover the same 18,718,021 pairs
and 6,119 Entities. These synthetic graphs have regular orderings and few
expensive searches.

| Input                  | Write ranks (ms) | Sort each subject (ms) | Scan endpoints (ms) | Paired sort / scan |
| ---------------------- | ---------------: | ---------------------: | ------------------: | -----------------: |
| Complete local orders  |              145 |                    577 |                  83 |  6.86 [6.45, 7.12] |
| Ties                   |              116 |                    385 |                  54 |  7.02 [6.87, 8.62] |
| One missing comparison |              119 |                    521 |                  83 |  6.33 [5.83, 7.13] |

The first graph orders each subject's incident distances by lexicographic pair
order. It omits the direct arrow between $(a-1,a)$ and $(a,a+1)$ for each
interior $a$. The path through $(a-1,a+1)$ proves each of these 6,117
comparisons. The second ties groups of up to four consecutive distances with the
same smaller endpoint. The third removes a necessary arrow near the end of the
ordering. It stays connected and fails both checks. The additional `chain` rows
in [the raw data](results.csv) exercise the global-order shortcut. Its flag is
computed before timing, so the tiny timed flag lookup excludes establishing
uniqueness.

Times are column medians over 16 paired repetitions after one warm-up. Order
within each block is shuffled. All 16 comparisons in every row favored the scan.
Brackets give simultaneous 95% intervals for median ratios from the third and
fourteenth ordered ratios using a Bonferroni-adjusted sign test. The intervals
assume independent repetitions and describe timing variation on these fixed
inputs. Other system activity can affect nearby runs. Peak process memory was at
most 576 MiB, including the graph and output. The executable also compares all
three checks with transitive closure for every individual question on 2,000
small graphs after removing random edges.

## Scaling limits

At one million Entities the minimum is 499,999,499,999 decisions. With four
32-bit fields per decision even the minimum input takes about 8 TB. This is a
size calculation for a specific representation. An explicit table with a
different rank for each pair needs 39 bits per rank, about 2.44 TB packed. A
64-bit last-seen table costs only 8 MB. General compilation still needs storage
for the pairs, graph, ordering and searches. At this scale plan for disk-backed
construction, 64-bit indices and offsets, and output written in blocks. Neither
the bounded prototype nor its timings establish the speed of an out-of-core
build.

## Reproduction

From the axioms repository root on Linux, run on one CPU with a 3 GiB
address-space limit. The following emits fresh results in a separate directory.

```sh
d=ai/inference/experiments/algorithms/compiler/certify
out=$(mktemp -d)
g++ -std=c++20 -Wall -Wextra -O3 -march=native "$d/certify.cpp" -o "$out/check"
g++ -std=c++20 -Wall -Wextra -O3 -march=native "$d/ordered.cpp" -o "$out/ordered"
"$out/check"
head -1 "$d/results.csv" > "$out/results.csv"
for kind in chain local ties gap; do
  flock /tmp/axioms-compiler-bench.lock taskset -c 7 timeout 110s prlimit --as=3221225472 -- "$out/check" 6119 "$kind" 16 62171 >> "$out/results.csv"
done
flock /tmp/axioms-compiler-bench.lock taskset -c 7 timeout 110s prlimit --as=3221225472 -- "$out/ordered" > "$out/ordered.csv"
```
