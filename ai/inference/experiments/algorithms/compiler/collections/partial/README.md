# Compressing a partial word graph

**Share rows of the graph when the incoming and outgoing neighbors match. Keep a
tag to distinguish separate groups of tied distances.** On
[the word data](https://github.com/mkanat/space-ai/blob/f2d6e7a/space/words.csv)
this saved about 20% of the space for group numbers and reachability lists.
Using 16-bit entries saved another half when the numbers fit. Neither change
guaranteed faster queries. The entire file includes other data, so its
percentage saving would be smaller.

We also tried privately encoding the answers using comparisons of disjoint
distances. Simple Collections can express each such comparison. One method
reduced the number of arrows by about 20% but **increased** the storage for
lists of reachable groups by 23% and slowed lookups.

## Layouts

First merge the tied distances. Remove an arrow whenever another path gives the
same comparison. The resulting graph is acyclic. An individual question compares
two distances sharing a subject. Groups tie when identical and have a forced
preference when one can reach the other.

We tested five [encodings](encode.py).

- **Base** is the reduced graph. Each distance has a group number and each group
  has its own row.
- **Strict** adds a private arrow between incomparable groups X and Y with
  disjoint Entity sets. For example, to compare AB and CD, let (A,C) compare
  (B,C) with (A,D). This compares half of each length. Adding X to Y can create
  paths only from ancestors of X to descendants of Y, including both endpoints.
  Reject the arrow if any new path connects groups sharing an Entity. Otherwise
  every old direct arrow between those two sets now has an alternative path.
  Enumerate candidates from those old arrows. Make one greedy pass in descending
  order of initial removal count, breaking ties by group number. Recheck every
  candidate against the current graph and require at least two removals. No ties
  are changed.
- **Merge** finds groups with identical sets of immediate predecessors and
  identical sets of immediate successors. Give them one common row number if
  their Entity sets are pairwise disjoint. Within each matching set, consider
  larger Entity sets first, using the first compatible row. Each merger is
  equivalent to a private tie between disjoint distances.
- **Two** shares a row between up to two groups with matching neighborhoods,
  even when they share an Entity. Use one low bit of the group code to
  distinguish the two. Identical codes mean a tie. Equal row numbers with
  different tags mean incomparable distances.
- **Tag** does the same with up to 16 groups per row and four tag bits.

Groups with identical incoming and outgoing neighbors are incomparable. All
their strict relationships to outside groups are identical. Any path through one
can instead go through the other. Thus Two and Tag retain every comparison of
distances, even disjoint ones. Compute the signatures from the original reduced
graph once. After sharing rows, deduplicate the arrows and assign a topological
number to each row. A compiler can also share identical neighborhoods before
reduction, though redundant arrows may hide opportunities.

### Example

Suppose AB and CD are each shorter than both AC and BD. All four comparisons
involve a shared endpoint. There are four arrows between four groups. AB and CD
have identical neighbors, as do AC and BD. Two rows and one arrow suffice. Merge
would implicitly tie AB with CD and AC with BD, which the original decisions
never established. Two can distinguish all four groups with their tags.

Strict and Merge preserve individual answers **only** when used directly. Never
use their additional paths or ties as constraints on a Collection question. An
independent decoder can recover the original inferences by taking all forced
individual answers and rebuilding the graph from just those. Every original
decision is included and every recovered individual answer already followed from
those decisions. This recovers the logical information without recovering which
decisions were originally supplied.

## Sizes and correctness

The [size report](sizes.csv) uses 32-bit entries. The two byte columns include
one code per observed pair, one offset per row plus a final sentinel and one
destination per arrow or per strict successor, respectively. These are
alternatives. Both omit the label and pair keys, explicit decisions, file header
and other indexes. Extra counts newly asserted ordered relationships between
original groups, counting a new tie twice.

| Layout |   Rows | Arrows | Strict successors |  Extra | Graph bytes | Closure bytes |
| ------ | -----: | -----: | ----------------: | -----: | ----------: | ------------: |
| Base   | 27,161 | 31,643 |            38,568 |      0 |     356,044 |       383,744 |
| Strict | 27,161 | 25,181 |            60,709 | 22,141 |     330,196 |       472,308 |
| Merge  | 20,969 | 21,168 |            27,130 | 12,460 |     289,376 |       313,224 |
| Two    | 20,428 | 20,592 |            26,022 |      0 |     284,908 |       306,628 |
| Tag    | 20,297 | 20,449 |            25,590 |      0 |     283,812 |       304,376 |

The 30,206 distances start with 3,045 ties in a spanning forest. Counting Strict
as decisions gives 28,226 versus 34,688 in Base. Merge adds 6,192 private ties
for a total of 30,405 decisions. Two and Tag share data in memory while
retaining all the original logical distinctions.

The checker compares reachability sets on the old groups, rejects any new
relation on distances with a shared Entity and verifies that projecting back to
shared-Entity comparisons recovers the original paths. All 756,915 individual
questions with two observed distances were compared with the
[independent closure implementation](../../../chains.py). Unobserved distances
still give open answers under every layout. The encoder explicitly computes
closure for these checks. Its shortcut search can be expensive on deep graphs.
We tested it on the original file only.

## Query cost

The [C++ trial](lookups.cpp) begins with two observed pair IDs per question. It
reads their codes, compares them for equality and otherwise does one binary
search in the sorted strict successor list. It writes a mask per question and
checks every mask outside the timer. This times resident lookups alone. The
164-copy case uses independent copies of the compiled arrays, shifting group
numbers and picking a random copy per question. Its 1,003,516 Entities have the
same local structure as the original word data.

| Layout | 32-bit, one copy (ms) | 32-bit, 164 copies (ms) | 16-bit, one copy (ms) |
| ------ | --------------------: | ----------------------: | --------------------: |
| Base   |                 8.374 |                  28.999 |                 8.389 |
| Strict |                10.492 |                  34.443 |                10.351 |
| Merge  |                 8.559 |                  27.315 |                 8.608 |
| Two    |                 8.740 |                  27.986 |                 8.868 |
| Tag    |                 8.535 |                  27.859 |         Exceeds width |

Each entry is the median over 32 randomized blocks of all 756,915 questions. In
the 16-bit experiment the same batch also ran with the 32-bit Base index (8.498
ms). Two with 16-bit entries used **153,314 bytes**, compared with **191,872
bytes** for 16-bit Base. Its time ratio to 16-bit Base was 1.058 [1.053, 1.061].
Check code widths and offsets before narrowing. The 16-bit limit is unsuitable
for the combined 164-copy index.

For 32-bit entries Strict's time ratio to Base was 1.252 [1.248, 1.255] on one
copy. On 164 copies Tag's ratio was 0.964 [0.946, 0.986]. An
[earlier 32-bit pilot](pilot.csv) on 164 copies did not clearly separate Tag
from Base. Choose sharing for its space saving. The small speed difference at
this size may depend on load and code generation.

The [report](report.py) checks the [final trials](times.csv). Ratios are medians
of paired ratios. The intervals use binomial tails adjusted for 12 comparisons
for simultaneous 95% coverage under independent blocks. We randomized question
and method order, discarded one warm-up per case, and ran one method at a time
on logical CPU 7. Other activity may affect nearby trials. Peak memory for the
process holding all five layouts in the largest run was 305 MiB.

## Reproduction

From the axioms repository root on Linux with GCC 16.2.1 and Python 3.13, run
the following commands. The temporary directory holds the query and index files.
The compiler writes 32-bit arrays and the trial converts the applicable ones to
16-bit arrays before measurement.

```bash
d=ai/inference/experiments/algorithms/compiler/collections/partial
out=$(mktemp -d)
pkg=ai.inference.experiments.algorithms.compiler.collections.partial
locked=(flock /tmp/axioms-compiler-bench.lock taskset -c 7 timeout 100s prlimit --as=2147483648 --)
"${locked[@]}" .venv/bin/python -m "$pkg.encode" "$HOME/projects/space-ai/space/words.csv" "$out"
"${locked[@]}" g++ -std=c++20 -march=native -O3 -Wall -Wextra "$d/lookups.cpp" -o "$out/lookups"
"${locked[@]}" "$out/lookups" "$out" > "$out/times.csv"
.venv/bin/python -m "$pkg.report" "$out"
```
