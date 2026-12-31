// The only evidence about F in a demonstration is its visible spelling row.
#pragma once
#include "geometry.hpp"
#include <map>
#include <set>
#include <utility>

namespace move_order {
struct Example {
  int passage{};
  Words question;
  Words answer;
};
using Index = std::map<Key, std::vector<Site>>;

struct Archive {
  std::vector<Words> paragraphs;
  std::vector<Example> examples;
  Index direct, shuffled;
  size_t shifted{}, absent{}, multiple{}, direct_sites{}, shuffled_sites{};

  Prompt at(int n) const {
    auto &r = examples[n];
    return {paragraphs[r.passage], r.question};
  }

  // Each distinct folded answer counts once in the rotation within its passage.
  void build() {
    std::vector<std::vector<int>> members(paragraphs.size());
    std::vector<int> where;
    for (int n = 0; n < int(examples.size()); ++n) {
      auto &r = examples[n];
      auto &m = members[r.passage];
      auto it = std::find_if(m.begin(), m.end(), [&](int j) {
        return examples[j].answer == r.answer;
      });
      where.push_back(it - m.begin());
      if (it == m.end())
        m.push_back(n);
    }
    for (int n = 0; n < int(examples.size()); ++n) {
      auto text = at(n);
      auto &r = examples[n];
      auto &m = members[r.passage];
      int j = m[(where[n] + 1) % m.size()];
      shifted += m.size() > 1;
      auto actual = occurrences(text.p, r.answer);
      auto rotated = occurrences(text.p, examples[j].answer);
      absent += actual.empty();
      multiple += actual.size() > 1;
      pairs(text, [&](Pair x) {
        auto k = x.key(text.q);
        for (auto f : actual) {
          auto h = Shape::at(x, f);
          if (h.usable()) {
            direct[k].push_back({n, x, f, h});
            ++direct_sites;
          }
        }
        for (auto f : rotated) {
          auto h = Shape::at(x, f);
          if (h.usable()) {
            shuffled[k].push_back({n, x, f, h});
            ++shuffled_sites;
          }
        }
      });
    }
  }
};

struct Offer {
  Pair anchors;
  Interval f;
  int paragraph;
  const Site *source;
  Score rank;
};
struct Agreement {
  Offer first{};
  std::set<int> passages;
};

struct Reply {
  Offer choice{};
  int elected{}, ties{}, best{};
  bool active() const { return choice.source != nullptr; }
};

// Many Q/P alignments can come from one passage. Allow it to vote only once
// for a given target interval among the strongest alignments.
struct Ballot {
  Score high{};
  std::map<Interval, Agreement> leaders;
  void add(const Offer &offer) {
    if (leaders.empty() || high < offer.rank) {
      leaders.clear();
      high = offer.rank;
    }
    if (high != offer.rank)
      return;
    auto &members = leaders[offer.f];
    if (members.passages.empty())
      members.first = offer;
    members.passages.insert(offer.paragraph);
  }
  Reply result() const {
    Reply out;
    out.best = int(leaders.size());
    for (auto &[f, group] : leaders) {
      int count = int(group.passages.size());
      if (count > out.elected) {
        out.choice = group.first;
        out.elected = count;
        out.ties = 1;
      } else if (count == out.elected) {
        ++out.ties;
      }
    }
    return out;
  }
};

struct Balanced {
  Ballot first, last;
  int eligible{};
  void fill(const std::vector<Offer> &pool, const std::set<int> &ids, int n) {
    eligible = int(ids.size());
    first = Ballot{};
    last = Ballot{};
    int hi = *std::next(ids.begin(), n - 1);
    int lo = *std::next(ids.rbegin(), n - 1);
    for (auto &x : pool) {
      if (x.paragraph <= hi)
        first.add(x);
      if (x.paragraph >= lo)
        last.add(x);
    }
  }
};

using Pools = std::array<std::vector<Offer>, 2>;
struct Comparison {
  Pair anchor{};
  Balanced direct, opposite;
  bool improve(Pair x) const {
    return direct.eligible == 0 || x.priority() < anchor.priority();
  }
  void consider(Pair x, const Pools &pool) {
    if (pool[0].empty() || pool[1].empty() || !improve(x))
      return;
    anchor = x;
    std::array<std::set<int>, 2> ids;
    for (int d : {0, 1})
      for (auto &o : pool[d])
        ids[d].insert(o.paragraph);
    int n = int(std::min(ids[0].size(), ids[1].size()));
    direct.fill(pool[0], ids[0], n);
    opposite.fill(pool[1], ids[1], n);
  }
};

struct Elections {
  const Archive &archive;
  Prompt request;
  Ballot cross, same, changed, flipped, ignored, mirror, positions, literal,
      stretch, shuffle;
  Comparison balanced, unique;
  int pairs_seen{}, both{}, distinct{};
  Elections(const Archive &a, Prompt q) : archive(a), request(q) {}

  void evaluate(Pair x, const Site &s, Interval f, bool rotating,
                bool reflecting, Pools &pool) {
    auto y = s.anchors;
    auto source = archive.at(s.example);
    auto shape = reflecting ? s.shape.mirror() : s.shape;
    Offer o{x, f, archive.examples[s.example].passage, &s,
            score({request, x, f}, {source, y, s.f}, shape, reflecting)};
    if (rotating) {
      shuffle.add(o);
      return;
    }
    if (reflecting) {
      mirror.add(o);
      return;
    }
    bool swap = x.reversed() != y.reversed();
    if (!swap)
      stretch.add(o);
    if (f.width != s.f.width)
      return;
    pool[swap].push_back(o);
    ignored.add(o);
    if (swap) {
      flipped.add(o);
      return;
    }
    cross.add(o);
    (x.reversed() ? changed : same).add(o);
    if (equal(x.a.query().in(request.q), y.a.query().in(source.q)) &&
        equal(x.b.query().in(request.q), y.b.query().in(source.q)))
      literal.add(o);
    o.rank = {x.coverage(), -shape.u - shape.v, 0, 0};
    positions.add(o);
  }

  void search(Pair x, const Index &index, bool rotating, Pools &pool) {
    auto it = index.find(x.key(request.q));
    if (it == index.end())
      return;
    for (auto &s : it->second) {
      bool swap = x.reversed() != s.anchors.reversed();
      if (swap && rotating)
        continue;
      auto f = s.shape.place(x, s.f.width, !swap && !rotating);
      if (f.fits(request.p))
        evaluate(x, s, f, rotating, false, pool);
      if (swap) {
        auto reflected = s.shape.mirror().place(x, s.f.width, false);
        if (reflected.fits(request.p))
          evaluate(x, s, reflected, false, true, pool);
      }
    }
  }

  void run() {
    pairs(request, [&](Pair x) {
      ++pairs_seen;
      Pools pool;
      search(x, archive.direct, false, pool);
      search(x, archive.shuffled, true, pool);
      if (!pool[0].empty() && !pool[1].empty()) {
        ++both;
        balanced.consider(x, pool);
        if (x.unique(request)) {
          ++distinct;
          unique.consider(x, pool);
        }
      }
    });
  }
};
} // namespace move_order
