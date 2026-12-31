// In a row aligned on one observed spelling, columns are -6..-1, +1..+6.
#pragma once
#include "books.hpp"
#include <algorithm>

constexpr Id max_rows = 65536;
constexpr Id radius = 6;
constexpr Id width = 2 * radius;
using Row = std::array<Id, width>;
static_assert(sizeof(Row) == 48);

inline Row around(const std::vector<Id> &paragraph, std::size_t i) {
  Row result{};
  for (Id j = 1; j <= radius && i >= j; ++j)
    result[radius - j] = paragraph[i - j];
  for (Id j = 1; j <= radius && i + j < paragraph.size(); ++j)
    result[radius + j - 1] = paragraph[i + j];
  return result;
}

// Zero-based midpoint in the j-th of k equal portions of n observations.
inline Id midpoint(Id n, Id k, Id j) {
  return (Count(2 * j + 1) * n) / (2 * k);
}

inline std::vector<Count> index_rows(const std::vector<unsigned char> &alpha,
                                     const std::vector<Id> &uses) {
  require(alpha.size() == uses.size(), "inconsistent inventory");
  std::vector<Count> starts{0};
  starts.reserve(uses.size() + 1);
  for (Id w = 0; w < uses.size(); ++w)
    starts.push_back(starts.back() +
                     (alpha[w] ? std::min(max_rows, uses[w]) : 0));
  return starts;
}
