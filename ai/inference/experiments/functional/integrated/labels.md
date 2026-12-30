# Learning numbers for the Entities

A useful formula can depend on numbers that are missing from the input. For
example, two groups may be interleaved throughout the list. Giving each Entity a
group number lets a single test tell whether two Entities belong to the same
group. The original Entity numbers remain available for computing the rank.

For 32 or more Entities the [compiler](search.cpp) tries up to three additional
assignments of numbers from [this search](labels.hpp). It drops duplicates and
constant assignments. Several Entities may share the same number. A file using
an assignment stores one number per Entity at the bit width of the largest
number. A binary grouping of 768 Entities takes 96 bytes. Using the original
numbers alone costs no extra bits per Entity.

The following searches use the rank minus one, from 0 through 15. They use the
same 128 reference positions in each row, sampled across the Entity list. They
also use a sample of 8,192 unordered pairs drawn with replacement. Fixed random
seeds make the fits repeatable.

## Groups

1. Represent each Entity by its 128 values against the references. Fill any self
   position with zero.
2. Try two, four and eight groups. For each group count, try two ways to measure
   the distance from a row to the center of a group. One counts mismatches and
   uses the most common value in each column. The other uses squared differences
   from rounded column means.
3. Start with the first row as a center. Favor rows far from the existing
   centers when choosing each additional center. Alternate updating centers and
   assigning rows to their nearest center for up to five rounds.
4. Separate the sampled pairs by the unordered pair of group numbers. Within
   each part, try predicting zero, the sum, the absolute difference and the
   bitwise exclusive or of the original Entity numbers. Subtract predictions
   modulo 16 and estimate the bits needed to record the errors from their
   empirical frequencies. Use the lowest estimate plus 48 bits per occupied
   part, then sum over the parts. Keep the grouping with the lowest total.

The 48 bits are a penalty for making many small parts. The final comparison uses
actual file sizes.

## Arithmetic coordinates

Try three starting rows, using the first Entity, an Entity with the largest row
sum and the 78th reference position. For each starting row try its values as
coordinates. Also try refining them under two assumptions. One models the
observed value as the sum of two coordinates and a constant modulo 16. The other
combines the same three terms by exclusive or.

Estimate the constant by taking the most common value implied by the sampled
pairs. Then update each coordinate by letting the reference Entities vote for
the value that would reproduce their observations. Skip self comparisons. Repeat
once. For addition, absorb the even part of the constant by adding half that
part to each coordinate modulo 16.

Score the resulting nine proposals by predicting the sum, exclusive or, absolute
difference, maximum, minimum or number of differing bits in two coordinates.
Keep the proposal giving the smallest empirical error cost under any of these
formulas.

## Two coordinates per Entity

The third proposal ordinarily assigns each Entity the rounded mean of its row,
excluding the self position. Two specialized searches can replace it. Both were
designed with knowledge of families in the [earlier experiment](../multiple/).
They receive only the table. They check every pair before accepting a solution.

Each Entity receives two numbers $x$ and $y$ from 0 through 15. The first
formula adds the two $x$ values modulo 16. The second takes the absolute
difference of the two $y$ values.

### Choose by group membership

Try this search for at least 512 Entities. Use the sum within each group and the
difference between groups. The [parity method](../multiple/interaction/)
identifies candidate groups by comparing the odd and even entries of entire
rows. Within a group, use three pair values to solve for one $x$, then use its
row to recover the others. Across groups, find a pair with value 15. Set its two
$y$ values to 0 and 15 and use those rows to recover the rest. Store
$x+16y+256g$, where $g$ is 0 or 1.

### Take the smaller result

If the first search fails and there are at least 256 Entities, try taking the
minimum of the two formulas on every pair. Store $x+16y$.

1. Find a sampled pair with value 15. Both formulas must give 15. Assign the
   first Entity $y=0$ and the second $y=15$. Reflecting all $y$ values gives the
   same differences.
2. Try the first $x$ from 0 through 7. The second must equal 15 minus the first.
   Adding 8 to all $x$ values modulo 16 leaves each sum unchanged.
3. Give every other Entity all 256 possible assignments. Whenever an Entity's
   assignment is known, use its row to discard incompatible assignments for each
   other Entity. Every time only one possibility remains, add that Entity to the
   queue of known assignments.
4. Reject a trial if any pair disagrees, any Entity runs out of possibilities or
   the queue empties with any Entity still undecided.

The searches for both formulas recovered every pair in their respective three
development cases. This tests recovery when the family is already known.

## Testing the minimum search

We ran the minimum search on 100 more random assignments for 768 Entities. It
recovered **95 of 100 lists** exactly. In all five failures, the sample missed
every pair with value 15. As a separate check we supplied the first such pair in
the table. All five then succeeded. This extra scan is absent from the measured
compiler.

We repeated the test after flipping the low bit of the first entry, and again
with all $y$ values restricted to 0 through 14. Both runs gave zero exact
recoveries in 100 trials. In the latter case the formula still describes the
data exactly, but the search cannot start. Other proposals and corrections
remain available in the compiler.

The following standalone control checks every recovered value with the
[decoder's function](functions.hpp). The columns give the test number, exact
recoveries, lists where the sample missed all available pairs with value 15, and
additional recoveries after supplying the missing example.

```sh
d=ai/inference/experiments/functional/integrated
g++ -std=c++20 -O2 -I"$d" -x c++ - -o tmp/labels_controls <<'EOF'
// Standalone controls for the minimum of a sum and an absolute difference.
#include "common.hpp"
#include "functions.hpp"
#include "labels.hpp"
#include <iostream>
#include <stdexcept>
using namespace fc;

int main() {
  constexpr int n = 768;
  for (int control = 0; control < 3; ++control) {
    int solved = 0, missedAnchor = 0, rescued = 0;
    for (int seed = 34001; seed <= 34100; ++seed) {
      std::mt19937 rng(seed);
      std::vector<int> id(n);
      for (int &z : id) {
        int x = rng() % 16;
        int y = rng() % (control == 2 ? 15 : 16);
        z = x + 16 * y;
      }
      Table t{n, {}};
      Point anchor{};
      for (int a = 0; a < n; ++a)
        for (int b = a + 1; b < n; ++b) {
          int v = std::min((id[a] + id[b]) & 15,
                           std::abs((id[a] >> 4) - (id[b] >> 4)));
          if (control == 1 && a == 0 && b == 1)
            v ^= 1;
          if (v == 15 && !anchor.v)
            anchor = {a, b, 0, 0, v};
          t.values.push_back(v);
        }
      label_search::Search search(t);
      auto z = search.superposed();
      if (!z.empty()) {
        ++solved;
      } else if (anchor.v &&
                 std::none_of(search.sample.begin(), search.sample.end(),
                              [](Point p) { return p.v == 15; })) {
        ++missedAnchor;
        search.sample.push_back(anchor);
        z = search.superposed();
        if (!z.empty())
          ++rescued;
      }
      if (!z.empty())
        for (int a = 0; a < n; ++a)
          for (int b = a + 1; b < n; ++b)
            if (fn::feature(159, {a, b, z[a], z[b], 0}) != t.get(a, b))
              throw std::runtime_error("incorrect recovery");
    }
    std::cout << control << ',' << solved << ',' << missedAnchor << ','
              << rescued << '\n';
  }
}
EOF
tmp/labels_controls
```
