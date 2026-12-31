// Exact existence tests for a supplied sequence of real positions.
#pragma once
#include "../position.hpp"
#include <vector>

namespace paths {
using namespace prose;
constexpr std::array<Id, 10> lengths{1, 2, 3, 6, 12, 18, 24, 36, 60, 120};

enum Kind { silent, attached, shorter, alone, absent, kinds };

inline Kind status(Id start, Id end, Id h) {
  if (!start)
    return silent;
  if (end >= start + h)
    return attached;
  if (end > h)
    return shorter;
  return end == h ? alone : absent;
}

struct Limit {
  Id width, held, reset, step1, step6;
};

using Row = std::vector<Limit>;

// The deficit i+1-W(i) cannot decrease. Find the last cut that can keep
// the full present width and the last that can keep just one position.
inline void prepare(Row &row, std::span<const Literal> widths,
                    std::span<const Literal> one) {
  Id n = widths.size();
  row.resize(n);
  Id last = 0;
  for (Id i = 0; i < n; ++i) {
    Id w = widths[i].width;
    if (w > one[i].width || w > (i ? widths[i - 1].width + 1 : 1))
      throw std::runtime_error("Invalid projection");
    last = std::max(i, last);
    while (last + 1 < n && widths[last + 1].width > last + 1 - i)
      ++last;
    row[i] = {w, i, last, 0, 0};
  }
  for (Id i = n; i--;) {
    auto &x = row[i];
    if (!x.width)
      continue;
    if (i + 1 < n) {
      if (row[i + 1].width == x.width + 1)
        x.held = row[i + 1].held;
      if (one[i + 1].width >= x.width + 1)
        x.step1 = 1 + row[i + 1].step1;
    }
    if (i + horizon < n && one[i + horizon].width >= x.width + horizon)
      x.step6 = horizon + row[i + horizon].step6;
  }
}

struct Releases {
  Id limit, count;
  Releases(const Row &row, Id cut)
      : limit(row[cut].held), count(row[cut].width ? 0u : missing) {}

  // Requested lengths are increasing. Stride six can have a single
  // partial block when the whole requested continuation is shorter.
  Id events(const Row &row, Id cut, Id h, Id step) {
    if (count == missing)
      return missing;
    Id end = cut + h;
    if (h < step)
      return limit >= end ? 0 : row[cut].reset >= end ? 1 : missing;
    while (limit < end) {
      Id at = limit - (limit - cut) % step;
      if (row[at].reset < at + step)
        return count = missing;
      ++count;
      limit = row[at].reset;
    }
    return count;
  }
};
} // namespace paths
