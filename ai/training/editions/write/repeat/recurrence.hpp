#pragma once
#include "../write.hpp"
#include <set>

// Read a second X relative to an earlier alignment of the first X with
// some Y in the same training row. The later proposal can be any observed
// Collection, including one that changes the spelling of Y.
struct Recurrence {
  const Corpus &rows;
  struct Pair {
    Columns key;
    Site site;
    At distance;
  };
  std::map<std::pair<Id, Id>, std::vector<Pair>> groups;

  Recurrence(const PositionTable &t, const std::set<Id> &words) : rows(t.rows) {
    size_t pos = 0;
    for (int n = 0; n < int(rows.size()); ++n) {
      const auto &[a, b] = rows[n];
      struct Seen {
        int i, prior, j;
      };
      std::map<Id, Seen> first;
      for (int i = 0; i < int(a.size()) - 1; ++i) {
        if (pos < t.sites.size() && t.sites[pos].row == n &&
            t.sites[pos].z.first.x < i)
          throw std::runtime_error("Mismatched training order");
        const bool covered = pos < t.sites.size() && t.sites[pos].row == n &&
                             t.sites[pos].z.first.x == i;
        const auto *s = covered ? &t.sites[pos++] : nullptr;
        auto x = a[i];
        auto [found, new_x] = first.try_emplace(x, Seen{i, START, -1});
        auto &previous = found->second;
        if (new_x) {
          if (s && s->z.width() == 1 && s->z.height() == 1) {
            auto y = b[s->z.first.y];
            if (x != y && words.contains(y)) {
              previous.prior = y;
              previous.j = s->z.first.y;
            }
          }
          continue;
        }
        if (s && previous.prior != START && i >= previous.i + 3) {
          Pair obs{columns(a, b, s->z.first, Origin::Target),
                   *s,
                   {i - previous.i, s->z.first.y - previous.j}};
          groups[{x, previous.prior}].push_back(obs);
          groups[{x, START}].push_back(obs);
        }
        // The experiment concerns the first and second occurrence only.
        previous.prior = START;
      }
      while (pos < t.sites.size() && t.sites[pos].row == n) {
        if (t.sites[pos].z.first.x != int(a.size()) - 1)
          throw std::runtime_error("Missed a training interval");
        ++pos;
      }
    }
  }

  Vote count(Line a, Line draft, At p, Id prior, At distance = {}) const {
    auto it = groups.find({a[p.x], prior});
    if (it == groups.end())
      return {};
    auto desired = columns(a, draft, p, Origin::Target);
    std::array<std::vector<const Site *>, 2 * WIDE + 1> matching;
    for (auto &sample : it->second) {
      if (distance.x && sample.distance != distance)
        continue;
      auto &site = sample.site;
      if (!starts(a.subspan(p.x), site.z.left(rows[site.row].a)))
        continue;
      int d = 0;
      while (d < 2 * WIDE && sample.key[d] == desired[d])
        ++d;
      matching[d].push_back(&site);
    }
    Tallies ballots;
    for (int d = 2 * WIDE; d >= 1; --d) {
      if (matching[d].empty())
        continue;
      for (auto s : matching[d]) {
        auto &item = rows[s->row];
        ballots.enter(s->number, {s->z.width(), copy_part(s->z.right(item.b))});
      }
      auto winner = ballots.best(d, Choice::Consistent);
      if (winner.valid())
        return winner;
    }
    return {};
  }
};
