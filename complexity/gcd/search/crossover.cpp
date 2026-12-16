#include "measurements.hpp"
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
using namespace gcd_cost;

namespace {
constexpr int limit = 16384;
struct Row {
  int64_t count = 0, first = 0, second = 0;
  int worst1 = 0, worst2 = 0;
  void merge(const Row &other) {
    count += other.count;
    first += other.first;
    second += other.second;
    worst1 = max(worst1, other.worst1);
    worst2 = max(worst2, other.worst2);
  }
};
} // namespace

int main() {
  vector<Row> rows(limit + 1);
#pragma omp parallel for schedule(dynamic, 8)
  for (int q = 2; q <= limit; ++q) {
    Row row;
    for (int p = 1; 2 * p <= q; ++p) {
      if (gcd(p, q) > 1)
        continue;
      int copies = 2 * p == q ? 1 : 2;
      int a = Compact{}.measure(p, q - p, 1).work();
      int b = Compact{}.measure(p, q - p, 2).work();
      row.merge({copies, a * copies, b * copies, a, b});
    }
    rows[q] = row;
  }
  Row total;
  int last = 2;
  cout << "N,count,sum1,sum2,W1,W2\n";
  for (int n = 2; n <= limit; ++n) {
    total.merge(rows[n]);
    auto [count, a, b, w1, w2] = total;
    int sign = (a > b) - (a < b);
    if (sign != last || n == limit || has_single_bit(unsigned(n)))
      cout << n << "," << count << "," << a << "," << b << "," << w1 << "," << w2 << "\n";
    last = sign;
  }
}
