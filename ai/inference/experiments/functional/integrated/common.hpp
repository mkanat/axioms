#pragma once
#include <cstdint>
#include <utility>
#include <vector>

namespace fc {
using Bytes = std::vector<uint8_t>;
struct Point {
  int a, b, x, y, v;
};

struct Table {
  int n;
  Bytes values;
  int get(int a, int b) const {
    if (a == b)
      return 0;
    if (a > b)
      std::swap(a, b);
    return values[a * (2 * n - a - 1) / 2 + b - a - 1];
  }
};
} // namespace fc
