#pragma once
#include "measurements.hpp"
#include <vector>
namespace gcd_cost {
// List reduced inputs in order using neighboring fractions. The tree
// compiler sorts targets independently by cross multiplication.
template <class Visit> void median_costs(int n, int count, Visit visit) {
  if (n < 2 || n > 16384 || count <= 0)
    throw invalid_argument("bad median sample");
  struct Label {
    uint16_t p, q;
  };
  vector<Label> labels;
  labels.reserve(count);
  int a = 0, b = 1, p = 1, q = n;
  while (p < q) {
    if (b * p - a * q != 1 || b + q <= n || q > n)
      throw logic_error("invalid neighbors");
    labels.push_back({uint16_t(p), uint16_t(q)});
    int k = (n + b) / q;
    int u = k * p - a, v = k * q - b;
    a = p;
    b = q;
    p = u;
    q = v;
  }
  if (int(labels.size()) != count || p != 1 || q != 1)
    throw logic_error("missing ratios");
  auto tree = [&](auto &&self, int lo, int hi, int reads, int moves) -> void {
    if (lo >= hi)
      return;
    int mid = lo + (hi - lo) / 2;
    unsigned p = labels[mid].p, q = labels[mid].q;
    ++reads;
    if (q != 2)
      moves += 2 + 2 * (bit_width(q) + popcount(p) + popcount(q));
    int pay = moves;
    if (p != 1 && p != q - 1) {
      auto [k, l] = unit(p, q, inverse(p, q));
      pay += 3 + digits((k + 1) / 2, (l + 1) / 2);
    }
    visit(Charge{reads, 2 * pay, q == 2 ? 0 : 2}, int(p), int(q));
    self(self, lo, mid, reads, moves);
    self(self, mid + 1, hi, reads, moves);
  };
  tree(tree, 0, count, 0, 0);
}
} // namespace gcd_cost
