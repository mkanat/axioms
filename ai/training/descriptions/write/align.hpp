// Hold one Collection in the paragraph fixed and keep its other witnesses.
// Test replacing a Collection repeated in a paragraph and its description.
#pragma once
#include "table.hpp"
#include <tuple>

namespace descriptions {
struct Source {
  Id page, visible, previous, width, extra;
  auto rank() const {
    return std::tuple{width, extra, missing - page, missing - visible,
                      missing - previous};
  }
};
struct Range {
  Id offset, width;
  Span sites;
};
inline constexpr Id selected = 256;
inline constexpr Id windows = 64;
inline constexpr Id nearby = 16;
inline std::vector<Source> align(const Data &data, Span visible) {
  std::vector<Range> intervals;
  Id best = 0;
  auto &index = data.long_row;
  for (Id i = 0; i < visible.size(); ++i) {
    auto [width, sites] = index.match(visible.subspan(i));
    if (width)
      intervals.push_back({i, width, sites});
    best = std::max(best, width);
  }
  if (!best)
    return {};
  std::ranges::sort(intervals, {}, [](const Range &q) {
    return std::tuple{missing - q.width, q.sites.size(), q.offset};
  });
  std::vector<Source> rows;
  for (Id h = 0; h < std::min<size_t>(windows, intervals.size()); ++h) {
    auto [a, k, group] = intervals[h];
    if (k != best && (k < 3 || k + 2 < best))
      break;
    // Bound the initial search when a short Collection is very common.
    // Every retained witness is verified against the actual positions.
    Id take = std::min<size_t>(k == best ? 2048 : 128, group.size());
    for (Id j = 0; j < take; ++j) {
      Id pos = group[(uint64_t(j) * group.size()) / take];
      Id r = data.owners.at(pos), b = pos - index.rows.starts[r];
      auto prior = data.prose(r);
      Id further = Id(a == b) + Id(visible.size() - a == prior.size() - b);
      for (Id left = 1; left <= nearby && left <= a && left <= b; ++left)
        further += visible[a - left] == prior[b - left];
      for (Id right = k; right < k + nearby && a + right < visible.size() &&
                         b + right < prior.size();
           ++right)
        further += visible[a + right] == prior[b + right];
      rows.push_back({r, a, b, k, further});
    }
  }
  std::ranges::sort(rows, [](auto &a, auto &b) {
    if (a.page != b.page)
      return a.page < b.page;
    return a.rank() > b.rank();
  });
  auto unique = std::ranges::unique(rows, {}, &Source::page);
  rows.erase(unique.begin(), unique.end());
  auto stop = rows.begin() + std::min<size_t>(rows.size(), selected);
  std::partial_sort(
      rows.begin(), stop, rows.end(),
      [](const Source &a, const Source &b) { return a.rank() > b.rank(); });
  rows.erase(stop, rows.end());
  return rows;
}

struct Move {
  Id x, y, d, w, v, left, right;
  Id agreement() const { return left + right; }
  auto rank() const {
    return std::tuple{agreement(), std::min(left, right), missing - (w + v),
                      missing - w, missing - d,           missing - y,
                      missing - x};
  }
  bool crosses(const Move &m) const {
    return (x < m.x + m.w && m.x < x + w) || (y < m.y + m.v && m.y < y + v) ||
           (d < m.d + m.v && m.d < d + v);
  }
};
using Moves = std::vector<Move>;
inline constexpr Id extent = 5;

inline Id word(Span text, Id p) { return p < text.size() ? text[p] : 0; }

// Require both sides to agree, counting Start and End as genuine positions.
// A shared first or last Mass belongs on the flank, outside the difference.
inline Moves differences(Span visible, Span prior, Span name) {
  Moves candidates;
  for (Id d = 0; d < name.size(); ++d) {
    for (Id y = 0; y < prior.size(); ++y) {
      if (prior[y] != name[d])
        continue;
      for (Id x = 0; x < visible.size(); ++x) {
        if (visible[x] == prior[y] ||
            word(visible, x - 1) != word(prior, y - 1))
          continue;
        Id left = 0;
        while (x > left && y > left &&
               visible[x - 1 - left] == prior[y - 1 - left])
          ++left;
        left += Id(x == left && y == left);
        for (Id v = 1;
             v <= extent && d + v <= name.size() && y + v <= prior.size();
             ++v) {
          if (prior[y + v - 1] != name[d + v - 1])
            break;
          for (Id w = 1; w <= extent && x + w <= visible.size(); ++w) {
            if (prior[y + v - 1] == visible[x + w - 1] ||
                word(prior, y + v) != word(visible, x + w))
              continue;
            Id right = 0;
            while (x + w + right < visible.size() &&
                   y + v + right < prior.size() &&
                   visible[x + w + right] == prior[y + v + right])
              ++right;
            right += Id(x + w + right == visible.size() &&
                        y + v + right == prior.size());
            if (includes(visible, prior.subspan(y, v)) ||
                includes(prior, visible.subspan(x, w)))
              continue;
            candidates.push_back({x, y, d, w, v, left, right});
          }
        }
      }
    }
  }
  std::ranges::sort(candidates, std::greater{}, &Move::rank);
  return candidates;
}
enum class Change { all, equal, first, shift, both };
inline Moves choose(const Moves &steps, Id minimum = 4,
                    Change how = Change::all) {
  Moves active;
  for (auto &m : steps) {
    if (m.agreement() < minimum)
      break;
    if (how == Change::equal && m.w != m.v)
      continue;
    if (how == Change::both && std::min(m.left, m.right) < 2)
      continue;
    if (std::ranges::any_of(active, [&](auto &b) { return b.crosses(m); }))
      continue;
    active.push_back(m);
    if (how == Change::first)
      break;
  }
  std::ranges::sort(active, {}, &Move::d);
  return active;
}

inline Seq transfer(Span text, Span name, const Moves &selected,
                    bool shift = false) {
  Seq out;
  Id pos = 0;
  for (auto &m : selected) {
    out.insert(out.end(), name.begin() + pos, name.begin() + m.d);
    Id x = m.x;
    if (shift) {
      if (x + m.w < text.size())
        ++x;
      else if (x)
        --x;
    }
    out.insert(out.end(), text.begin() + x, text.begin() + x + m.w);
    pos = m.d + m.v;
  }
  out.insert(out.end(), name.begin() + pos, name.end());
  return out;
}
} // namespace descriptions
