// Observations about the position of a complete answer in its paragraph.
#pragma once

#include <algorithm>
#include <array>
#include <compare>
#include <cstdint>
#include <limits>
#include <map>
#include <span>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

namespace positions {
constexpr int radius = 16;
constexpr int width = 12;
constexpr int minimum_group = 128;
constexpr int minimum_form = 4;
using Id = uint32_t;
using Count = uint64_t;
using Key = uint64_t;
constexpr Id start = 10, end = 11;
struct Word {
  Id original;
  Id folded;
  Id form;
  auto operator<=>(const Word &) const = default;
};
using Row = std::vector<Word>;
using Terms = std::vector<Id>;
using Counts = std::unordered_map<Key, Count>;

inline Count count(const Counts &table, Key k) {
  auto pos = table.find(k);
  return pos == table.end() ? 0 : pos->second;
}

// Body occupies at most 48 bits, four per position, each nonzero.
// A distinct namespace gives the two exterior positions.
inline Key flank(Key body, const Row &p, int i, int j) {
  Key left = i > 0 ? p[i - 1].form : start;
  Key right = j < int(p.size()) ? p[j].form : end;
  return body | left << 56 | right << 60;
}
inline Key form(const Row &p, int i, int j) {
  Key result = 0;
  for (int k = i; k < j; ++k)
    result = result * 16 + p[k].form;
  return result;
}

// A prefix group has zero, one or two leading question words.
inline Key prefix(const Row &q, int k) {
  if (k == 0)
    return 0;
  return (Key(q[0].folded) << 32) | (k == 2 ? q[1].folded : 0u);
}
inline int size(const Row &q) { return static_cast<int>(q.size()); }

using Column = std::array<Count, 2 * radius + 1>;

struct Matrix {
  std::vector<Column> from_start, from_end;
  Column passage{};
  Counts hits;

  // Index radius is free because a contact never has displacement zero.
  // Store there all nonzero displacements combined.
  static void put(Column &v, int d) {
    ++v[radius + d];
    ++v[radius];
  }
  void add(const Row &p, const Row &q, int i, int j) {
    if (j - i <= width) {
      auto f = form(p, i, j);
      ++hits[f];
      ++hits[flank(f, p, i, j)];
    }
    if (q.size() > from_start.size()) {
      from_start.resize(q.size());
      from_end.resize(q.size());
    }
    for (int d = -radius; d <= radius; ++d) {
      if (!d)
        continue;
      int pos = d < 0 ? i + d : j + d - 1;
      if (pos < 0 || pos >= size(p))
        continue;
      for (int k = 0; k < size(q); ++k) {
        if (q[k].folded != p[pos].folded)
          continue;
        put(from_start[k], d);
        put(from_end[size(q) - k - 1], d);
        put(passage, d);
      }
    }
  }
};

struct Group {
  Matrix given, rotated;
};

struct Demonstration {
  Row question, answer;
  std::string order;
};
using Examples = std::map<Row, std::vector<Demonstration>>;
struct Inventory {
  Count examples{}, passages{}, sites{}, missing{}, repeated{}, changed{};
};

struct Training {
  Inventory audit;
  Counts groups, exposure;
  std::unordered_map<Key, Group> tables;
  std::map<Terms, Count> frequency;

  void record(const Demonstration &item) {
    ++audit.examples;
    for (int k = 0; k <= std::min(2, size(item.question)); ++k)
      ++groups[prefix(item.question, k)];
    if (size(item.answer) <= width) {
      Terms words;
      for (auto w : item.answer)
        words.push_back(w.folded);
      ++frequency[words];
    }
  }
  void align(const Row &p, const Demonstration &x, const Row &other) {
    int sites = 0;
    audit.changed += x.question != other;
    const Row &a = x.answer;
    if (a.empty())
      throw std::runtime_error("No answer in a demonstration");
    for (int i = 0; i + size(a) <= size(p); ++i) {
      if (!std::equal(a.begin(), a.end(), p.begin() + i))
        continue;
      ++sites;
      int j = i + size(a);
      for (int k = 0; k <= std::min(2, size(x.question)); ++k) {
        Key key = prefix(x.question, k);
        if (auto it = tables.find(key); it != tables.end())
          it->second.given.add(p, x.question, i, j);
      }
      for (int k = 0; k <= std::min(2, size(other)); ++k) {
        Key key = prefix(other, k);
        if (auto it = tables.find(key); it != tables.end())
          it->second.rotated.add(p, other, i, j);
      }
    }
    audit.sites += sites;
    audit.missing += sites == 0;
    audit.repeated += sites > 1;
  }
  void exposures(const Row &p, Count copies) {
    for (int i = 0; i < size(p); ++i) {
      Key f = 0;
      for (int j = i + 1; j <= std::min(i + width, size(p)); ++j) {
        f = 16 * f + p[j - 1].form;
        for (Key key : {f, flank(f, p, i, j)})
          if (auto it = exposure.find(key); it != exposure.end())
            it->second += copies;
      }
    }
  }
  explicit Training(Examples &examples) {
    audit.passages = examples.size();
    for (auto &[p, items] : examples)
      for (auto &x : items)
        record(x);
    tables.try_emplace(0);
    for (auto [g, n] : groups)
      if (n >= minimum_group)
        tables.try_emplace(g);
    for (auto &[p, items] : examples) {
      // Sorting within exact paragraphs makes replays independent of
      // the order in which the training file happened to be read.
      std::ranges::sort(items, {}, &Demonstration::order);
      for (size_t i = 0; i < items.size(); ++i)
        align(p, items[i], items[(i + 1) % items.size()].question);
    }
    for (auto [f, n] : tables.at(0).given.hits)
      if (n >= minimum_form)
        exposure.try_emplace(f, 0);
    for (auto &[p, items] : examples)
      exposures(p, items.size());
    for (auto [f, n] : exposure)
      if (n < count(tables.at(0).given.hits, f))
        throw std::runtime_error("Missing occurrence");
  }
  int match(const Row &q) const {
    for (int k = std::min(2, size(q)); k > 0; --k)
      if (tables.contains(prefix(q, k)))
        return k;
    return 0;
  }
};

} // namespace positions
