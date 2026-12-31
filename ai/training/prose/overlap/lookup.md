# Looking up arbitrary joint positions

A single query can use the [shared positional index](../files.md) directly.
[lookup.hpp](lookup.hpp) is an exact C++20 search for ordered Masses with
specified gaps. It reuses the index for contiguous runs of up to three, choosing
the shortest available list of candidate occurrences. Every match must include
that smaller Collection in its assigned position. Checking all its occurrences
therefore covers every possible match. The full comparison checks each specified
Mass and rejects intervening paragraph boundaries.

```cpp
#include "ai/training/prose/overlap/lookup.hpp"

// text, counts, positions are spans of the training index, in that order.
// a and b are distinct or equal positive IDs. They are three steps apart.
joint::Lookup index(text, counts, positions);
auto gap = prose::missing;
std::array pattern{a, gap, gap, b, gap};
auto visits = index.project(pattern).postings.size();
auto hits = index.each(pattern, [&](prose::Id start) {
  observe(text[start + 4]);
  return true;
}, true);
```

The index does not own its input arrays. An ID equal to `prose::missing` stands
for one unspecified position. There must be at least one fixed positive Mass.
Normally all positions must be real. Passing `true` permits a final wildcard to
stand for End as well. A final literal zero demands End. A leading wildcard
requires a position available in the same paragraph, even when the first
specified Mass comes later. Omit leading wildcards to leave the origin
unconstrained. Returning `false` from the visitor stops enumeration.
`index.contains(pattern)` tests existence only.

## Direct lookup cost

The [projection count](projection.py) and its
[recorded output](results/dev-projection.txt) use all 254,045 previously
selected development openings with five visible positions. For each pair of
those five Masses with at least one gap, the shortest posting list has the size
of the less frequent Mass. These are exact counts before checking the gaps, with
repeated queries counted separately.

| Query                          |     Count |     Median | 90th percentile | Sum of candidate starts |
| ------------------------------ | --------: | ---------: | --------------: | ----------------------: |
| One nonadjacent pair           | 1,524,270 |    259,088 |      25,442,159 |      15,751,904,080,763 |
| All six such pairs per opening |   254,045 | 25,310,194 |     180,417,128 |      15,751,904,080,763 |
| Visible positions 1, 3 and 5   |   254,045 |    105,382 |       2,317,662 |         753,219,080,835 |

Only the first 64 openings were used for the [timing check](benchmark.cpp). The
[raw timings](results/dev-benchmark.txt) separate projected work on **all**
questions from actual searches on questions with at most 2,048 candidates.
Timing starts after projection, includes a fresh projection and is sensitive to
disk cache and shared load. The median number of candidates at the last three
adjacent Masses was 313. When positions 1, 4 and 5 were specified it was 14,657.
When positions 1, 3 and 5 were specified it was 198,658. For emitting from two
nonadjacent origins, only 22 of 384 queries qualified for timing. Timing the
easy queries says little about the cost of the others.

Use the direct routine for a single rare Collection or a bounded candidate list.
For many proposed continuations, the
[three-position search](collections/observe.cpp) and
[larger Collection search](depth/observe.cpp) instead collect all the questions
and check them in one training pass. They compare the complete keys after
hashing and keep the earliest position for each positive case. This changes how
the questions are answered, preserving the same evidence.

## Checks

Run from the repository root after the shared index and signed sample exist. The
[small test](test_lookup.cpp) compares all starts directly for 58,572 queries
over repeated and unknown Masses, including both final-wildcard policies and
explicit End. The `matches` column counts occurrences for the two emission rows
and positive existence queries elsewhere.

```bash
sha256sum --quiet -c ai/training/prose/overlap/lookup.sha256
d=tmp/symbols/prose/overlap
p=ai/training/prose/overlap
g++ -std=c++20 -Wall -Wextra -Werror -O3 "$p/test_lookup.cpp" -o "$d/test_lookup"
"$d/test_lookup"
g++ -std=c++20 -Wall -Wextra -Werror -O3 "$p/benchmark.cpp" -o "$d/benchmark"
"$d/benchmark" tmp/symbols 64 2048
python3 -m ai.training.prose.overlap.projection
```

## A separate check on the full scans

The [sample check](spot.py) gives only the required positions to the
[direct lookup](spot.cpp). It takes up to 512 distinct records from each source,
using a fixed seed of 20261231. For each arrangement and crossing record it asks
one random question at every size from three to six. For the surrounding words
it uses one random depth at the original positions and a second question with
the two outside words exchanged. The optional `--joint` adds one three-position
question per selected reply record in each layout.

The independent lookup checks exact first occurrences when the search stored
them and presence when only a bit was saved in the sampled row. It explicitly
skips questions with more than 2,048 possible starts, so these checks apply
chiefly to less frequent Masses. On the small pilot it lifts the limit. Of 1,124
pilot questions, 802 tested absences.

```bash
python3 -m ai.training.prose.overlap.spot dev --pilot
python3 -m ai.training.prose.overlap.spot dev --joint
```
