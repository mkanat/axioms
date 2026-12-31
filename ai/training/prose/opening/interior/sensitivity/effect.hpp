// Removing one occurrence can decrease the strongest common displacement
// by one only when every maximizing displacement uses that occurrence.
#pragma once

#include "format.hpp"

namespace probe {
using Rank = std::array<Id, 3>;
using Ranks = std::array<Rank, n_arms>;

// Current ranks for Tie, Mass, reversal, then Mass followed by closest length.
struct Similarity {
  Id S = 0, F = 0, R = 0, V = 0, A = 0, B = 0, M = 0, D = 0;

  static Rank order(Id best, Id a, Id b) {
    return {best, std::max(a, b), std::min(a, b)};
  }

  Ranks without(Flags f) const {
    Rank a = order(S - !!(f & forward), F - !!(f & left), R - !!(f & right));
    Rank b = order(V - !!(f & backward), A - !!(f & from_left),
                   B - !!(f & from_right));
    Id m = M - !!(f & mass);
    return {a, Rank{m}, b, Rank{m, missing - D}};
  }
};

struct Site {
  Id index, candidate;
  Similarity base;
  std::vector<Flags> delta;
};

struct Match {
  Id pos, direct, reverse;
};
struct Locations {
  std::vector<Id> x;
  Id used = 0;
};

class Overlays {
  Id m;
  std::unordered_map<Id, Locations> where;
  std::vector<Id> count, reversed, hits, opposite;
  std::vector<Match> pairs;

public:
  explicit Overlays(Span x) : m(x.size()) {
    require(m > 0, "Empty interior");
    for (Id i = 0; i < m; ++i)
      where[x[i]].x.push_back(i);
  }

  Id multiplicity(Id w) const { return where.at(w).x.size(); }

  Site compare(Id site, Id candidate, Span y, Id distance) {
    Id n = y.size();
    Site out{site, candidate, {}, std::vector<Flags>(m)};
    auto &s = out.base;
    s.D = distance;
    if (!n)
      return out;
    for (auto &[token, group] : where)
      group.used = 0;
    count.assign(m + n - 1, 0);
    reversed.assign(m + n - 1, 0);
    pairs.clear();
    for (Id j = 0; j < n; ++j) {
      auto it = where.find(y[j]);
      if (it == where.end())
        continue;
      auto &g = it->second;
      for (Id i : g.x) {
        Id d = m - 1 - i + j;
        Id r = m - 1 - i + n - 1 - j;
        pairs.push_back({i, d, r});
        s.S = std::max(s.S, ++count[d]);
        s.V = std::max(s.V, ++reversed[r]);
        auto &f = out.delta[i];
        f |= shared;
        if (d == m - 1)
          f |= left;
        if (d == n - 1)
          f |= right;
        if (r == m - 1)
          f |= from_left;
        if (r == n - 1)
          f |= from_right;
      }
      // The intersection multiplicity is min(prompt, donor). Removing
      // one prompt position lowers it only if the donor has enough copies.
      if (++g.used == g.x.size())
        for (Id i : g.x)
          out.delta[i] |= mass;
      s.M += g.used <= g.x.size();
    }
    if (pairs.empty())
      return out;
    s.F = count[m - 1];
    s.R = count[n - 1];
    s.A = reversed[m - 1];
    s.B = reversed[n - 1];
    Id maxima = std::ranges::count(count, s.S);
    Id reverse_maxima = std::ranges::count(reversed, s.V);
    hits.assign(m, 0);
    opposite.assign(m, 0);
    for (Match x : pairs) {
      hits[x.pos] += count[x.direct] == s.S;
      opposite[x.pos] += reversed[x.reverse] == s.V;
    }
    for (Id i = 0; i < m; ++i) {
      if (hits[i] == maxima)
        out.delta[i] |= forward;
      if (opposite[i] == reverse_maxima)
        out.delta[i] |= backward;
    }
    return out;
  }
};

struct Support {
  Rank score{};
  Id first = missing, n = 0;

  void add(Rank value, Id site) {
    if (value > score || !n) {
      score = value;
      first = site;
      n = 1;
    } else if (value == score) {
      ++n;
    }
  }
  bool better(const Support &b) const {
    if (score != b.score)
      return score > b.score;
    if (n != b.n)
      return n > b.n;
    return first < b.first;
  }
};
using Totals = std::array<Support, n_arms>;

struct Decision {
  Picks answer, sources;
  Id flags = 0;
};

class Election {
  std::vector<Totals> by_group;
  const std::vector<Site> &sites;

public:
  Election(const std::vector<Site> &entries, Id groups)
      : by_group(groups), sites(entries) {
    require(groups >= 2, "Uncontested decision");
  }

  // Iterate in unchanged physical order. A group is one symbolic proposal.
  // First maximize the evidence at sites within the group. Then compare
  // groups by their strongest evidence, count at that strength and first site.
  Decision vote(Id index, Id earlier) {
    std::ranges::fill(by_group, Totals{});
    Decision out{};
    for (auto &x : sites) {
      Flags f = index == missing ? 0 : x.delta[index];
      auto keys = x.base.without(f);
      out.flags |= f;
      if (x.index == earlier && (f & forward))
        out.flags |= selected;
      for (Id k = 0; k < n_arms; ++k)
        by_group[x.candidate][k].add(keys[k], x.index);
    }
    Totals best{};
    for (Id j = 0; j < by_group.size(); ++j)
      for (Id k = 0; k < n_arms; ++k) {
        auto &current = by_group[j][k];
        if (current.better(best[k])) {
          best[k] = current;
          out.answer[k] = j;
          out.sources[k] = current.first;
        }
      }
    return out;
  }
};
} // namespace probe
