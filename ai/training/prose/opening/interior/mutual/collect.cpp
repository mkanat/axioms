// Recount all occurrences of the observed W and all leading proposals of
// the observed alignment. No part of the desired answer is read.
#include "offer.hpp"
#include <cstring>

namespace mutual {
using Prior = probe::Original;
using Training = opening::Training;

struct Interval {
  Id begin, end;
};

class Articles {
  std::vector<Interval> ranges;
  Id previous = missing;
  size_t cursor = 0;

public:
  // All sites of a frame are ordered by row. Gather each retained
  // training article only once, extending to both paragraph boundaries.
  void take(const Training &train, Id row) {
    Id p = train.pages[row];
    if (p == previous)
      return;
    require(previous == missing || p > previous, "Unordered training pages");
    previous = p;
    Id a = row, b = row + 1;
    while (a && train.pages[a - 1] == p)
      --a;
    while (b < train.pages.size() && train.pages[b] == p)
      ++b;
    ranges.push_back({train.rows.starts[a], train.rows.starts[b]});
  }
  bool outside(Id pos) {
    while (cursor < ranges.size() && ranges[cursor].end <= pos)
      ++cursor;
    return cursor == ranges.size() || pos < ranges[cursor].begin;
  }
};

struct Occurrences {
  const Training &train;
  File<Id> positions;
  Occurrences(const Training &t, Source src)
      : train(t), positions(src.index() / "positions") {
    require(positions.size() == t.rows.tokens(), "Wrong occurrence table");
  }

  Span matches(Id first, Id middle, Id last) const {
    auto &count = train.counts;
    auto l = count[last], h = count[last + 1];
    auto index = positions.view().subspan(l, h - l);
    const auto &text = train.rows.words;
    return Span(std::ranges::equal_range(
        index, std::pair{middle, first}, {}, [&](Id pos) {
          Id prior = text[pos - 1];
          return std::pair{prior, prior ? text[pos - 2] : 0u};
        }));
  }

  // Every complete occurrence contains every triple. Scan the shortest
  // list, then require exact equality of all positions of the suffix.
  template <class F> void visit(Span w, F accept) const {
    require(w.size() >= 3, "No three-position ending");
    Id offset = 2;
    Span sites = matches(w[0], w[1], w[2]);
    for (Id j = 3; j < w.size(); ++j) {
      auto trial = matches(w[j - 2], w[j - 1], w[j]);
      if (trial.size() < sites.size()) {
        sites = trial;
        offset = j;
      }
    }
    auto text = train.rows.words.view();
    for (Id pos : sites) {
      if (pos < offset || pos - offset + w.size() >= text.size())
        continue;
      if (std::memcmp(w.data(), text.data() + pos - offset, w.size_bytes()))
        continue;
      accept(Id(pos - offset + w.size() - 1));
    }
  }
};

struct LiteralGroup {
  Id first = missing, other = missing, n = 0;
};

void literal(const Occurrences &rows, Span w, Literal v, Articles &pages,
             Collection &out) {
  std::unordered_map<Reply, LiteralGroup, opening::Hash> counts;
  std::vector<Reply> order;
  Id n = 0, highest = 0, previous = 0;
  auto data = rows.train.rows.words.view();
  rows.visit(w, [&](Id at) {
    require(at > previous, "Occurrence order changed");
    previous = at;
    ++n;
    auto reply = after(data, at);
    auto &group = counts[reply];
    if (!group.n) {
      group.first = at;
      order.push_back(reply);
    }
    if (pages.outside(at) && group.other == missing)
      group.other = at;
    highest = std::max(highest, ++group.n);
  });
  require(n == v.n && highest == v.votes && highest, "Different literal count");
  for (auto &words : order) {
    auto &group = counts.at(words);
    if (group.n == highest) {
      out.a.push_back({group.first, group.other, words});
      out.h.d += group.other != missing;
    }
  }
  out.h.a = out.a.size();
  require(out.h.a >= 2 && out.a.front().first == v.whole,
          "Changed literal tie");
}

struct Group {
  Id first, count = 0;
  Reply symbolic;
  probe::Support best{};
};

Span interior(Span p, const Prior &o) {
  if (p.size() <= o.a + o.z)
    return {};
  return p.subspan(o.a, p.size() - o.a - o.z);
}

void alignment(const Training &train, const File<opening::Site> &sites,
               Span ids, Span prefix, const Prior &o, Articles &pages,
               Collection &out) {
  std::unordered_map<Reply, Id, opening::Hash> labels;
  std::vector<Group> groups;
  std::vector<Id> entries;
  Id previous = missing;
  for (Id index : ids) {
    require(previous == missing || index > previous,
            "Unordered retained sites");
    previous = index;
    auto &s = sites[index];
    pages.take(train, s.row);
    auto proposal = opening::proposal(train, s, o.width);
    auto [it, added] = labels.emplace(proposal, groups.size());
    if (added)
      groups.push_back({index, 0, proposal});
    entries.push_back(it->second);
    require(++groups[it->second].count <= o.top,
            "Larger than the earlier maximum");
  }
  probe::Overlays compare(interior(prefix.subspan(o.width), o));
  for (Id i = 0; i < ids.size(); ++i) {
    auto &g = groups[entries[i]];
    if (g.count != o.top)
      continue;
    Id k = ids[i];
    auto y = interior(sites[k].middle(train), o);
    auto score = compare.compare(k, 0, y, 0).base;
    g.best.add(score.without(0)[0], k);
  }
  probe::Support winner;
  for (auto &g : groups) {
    if (g.count == o.top) {
      out.g.push_back({g.first, g.best, opening::surface(g.symbolic, prefix)});
      if (g.best.better(winner))
        winner = g.best;
    }
  }
  out.h.g = out.g.size();
  require(out.h.g >= 2 && out.h.g * o.top == o.n &&
              out.g.front().first == o.winners[0] &&
              winner.first == o.winners[1] &&
              winner.score == probe::Similarity::order(o.best, o.left, o.right),
          "Different alignment choice");
}

struct Study {
  Training train;
  Text target;
  File<opening::Site> sites;
  File<Id> ties;
  File<Prior> ballots;
  File<Literal> one;
  Occurrences rows;
  Binary dest;
  Study(Source s, const Path &opening, const Path &original, const Path &file)
      : train(s, opening), target(s.target()), sites(opening / "sites"),
        ties(opening / (s.split + ".ties")),
        ballots(original / (s.split + ".ballots")),
        one(s.table("literal", "one")), rows(train, s), dest(file) {}

  void run() {
    size_t i = 0, n = 0, total_a = 0, total_d = 0, total_g = 0, both = 0,
           maxpairs = 0, support = 0;
    for (auto &o : ballots.view()) {
      auto v = one[o.number];
      if (!(v.flags & 1))
        continue;
      while (i < ties.size() && ties[i] < o.number)
        i += ties[i + 1] + 2;
      require(i + 2 <= ties.size() && ties[i] == o.number &&
                  i + 2 + ties[i + 1] <= ties.size(),
              "Missing retained sites");
      auto pool = ties.view().subspan(i + 2, ties[i + 1]);
      i += pool.size() + 2;
      auto begin = target.starts[o.row];
      require(begin + o.cut - o.row - 3 == o.number &&
                  begin + o.cut < target.starts[o.row + 1] && v.width <= o.z &&
                  o.width + o.a + o.z < o.cut,
              "Wrong visible prompt");
      auto p = target.words.view().subspan(begin, o.cut);
      Articles pages;
      Collection out;
      out.h = {o.number, o.row, o.cut, 0, 0, 0, v.width, v.n};
      alignment(train, sites, pool, p, o, pages, out);
      literal(rows, p.last(v.width), v, pages, out);
      out.write(dest);
      ++n;
      support += v.n;
      total_a += out.a.size();
      total_g += out.g.size();
      total_d += out.h.d;
      size_t pairs = out.a.size() * out.g.size();
      both += pairs;
      maxpairs = std::max(maxpairs, pairs);
    }
    dest.close();
    std::cout << n << " double ties " << support << " literal sites " << total_a
              << " A " << total_d << " D " << total_g << " G " << both
              << " pairs " << maxpairs << " largest\n";
  }
};
} // namespace mutual

int main(int argc, char **argv) try {
  prose::require(argc == 6,
                 "Expected root, split, opening, ballots and destination");
  mutual::Study s({argv[1], argv[2]}, argv[3], argv[4], argv[5]);
  s.run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
