#pragma once
#include "corpus.hpp"
#include <algorithm>
#include <tuple>

constexpr Id max_width = 5, horizon = 6;
using Key = std::array<Id, 5>;
struct Occurrence {
  Id row, cut, width, step;
  Line start(const Corpus &c) const { return c.line(row).first(width); }
  Line before(const Corpus &c) const {
    return c.line(row).subspan(width, cut - width);
  }
  Id at(const Corpus &c, Id i) const {
    Line a = c.line(row);
    return cut + i < a.size() ? a[cut + i] : 0;
  }
};

struct Group {
  Key fixed;
  Id offset, n, repeats;
  std::vector<Occurrence> positive;
};
struct Matrix {
  std::vector<Occurrence> sites;
  std::vector<Group> groups;
  explicit Matrix(const std::string &out)
      : sites(read<Occurrence>(out + "/sites", true)) {
    std::ifstream f(out + "/frames");
    if (!f)
      throw std::runtime_error("No frames");
    Id count = 0;
    for (;;) {
      Group g;
      auto &k = g.fixed;
      if (!(f >> k[0] >> k[1] >> k[2] >> k[3] >> k[4] >> g.offset >> g.n >>
            g.repeats))
        break;
      if (g.offset != count || g.n > sites.size() - count)
        throw std::runtime_error("Invalid frame offsets");
      g.positive.reserve(g.repeats);
      for (Id j = 0; j < g.n; j++) {
        auto s = sites[count++];
        if (s.step < horizon)
          g.positive.push_back(s);
      }
      if (g.positive.size() != g.repeats)
        throw std::runtime_error("Incorrect repeat count");
      groups.push_back(std::move(g));
    }
    if (count != sites.size())
      throw std::runtime_error("Incomplete frame list");
  }
  std::span<const Occurrence> members(Id id) const {
    auto &g = groups.at(id);
    return std::span(sites).subspan(g.offset, g.n);
  }
};

struct Match {
  Id frame = 0, width = 0, b = 0, c = 0, repeats = 0;
  auto strength() const {
    return std::tuple(b + c, c, repeats, max_width - width);
  }
};
constexpr Id limit = 12;
struct Support {
  Id n = 0, pages = 0, types = 0, last = 0;
  Line x[3];
  void add(const Corpus &corpus, Occurrence s) {
    if (!n || last != s.row)
      pages++;
    last = s.row;
    ++n;
    if (types == 3)
      return;
    Line a = s.start(corpus);
    for (Id j = 0; j < types; j++)
      if (std::ranges::equal(x[j], a))
        return;
    x[types++] = a;
  }
};

Match extend(const Corpus &corpus, const Matrix &m, Line prefix, Id w,
             Id frame) {
  // Extend B to the right, C to the left. They may touch but may never
  // occupy the same position. Unknown letters in X are entirely permissible.
  auto p = prefix.subspan(w);
  auto &g = m.groups.at(frame);
  Key key = {p[0], p[1], p[p.size() - 3], p[p.size() - 2], p.back()};
  if (key != g.fixed)
    throw std::runtime_error("Inconsistent frame");
  Support table[limit + 1][limit + 1];
  Match choice;
  for (auto s : g.positive) {
    auto d = s.before(corpus);
    Id size = std::min(p.size(), d.size());
    Id b = 2, c = 3;
    while (b < limit && b + 3 < size && p[b] == d[b])
      ++b;
    while (c < limit && c + 2 < size &&
           p[p.size() - 1 - c] == d[d.size() - 1 - c])
      ++c;
    for (Id i = 2; i <= b; i++)
      for (Id j = 3; j <= c && i + j <= size; j++) {
        auto &z = table[i][j];
        z.add(corpus, s);
        if (z.pages >= 3 && z.types >= 3) {
          Match candidate{frame, w, i, j, z.n};
          if (candidate.strength() > choice.strength())
            choice = candidate;
        }
      }
  }
  if (!choice.width)
    throw std::runtime_error("Expected three pages and three values");
  return choice;
}
