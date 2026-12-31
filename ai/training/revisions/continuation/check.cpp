// Small exhaustive checks against direct enumeration, independent of the
// corpora.
#include "exchanges.hpp"
#include "lookup.hpp"
#include <iostream>
#include <map>

using namespace revision;

namespace {
using Words = std::vector<Id>;

struct Exhaust {
  Span old, prefix;
  Match winner{};
  void visit(Match m) {
    if (m.key() > winner.key())
      winner = m;
    for (Id i = m.a; i < old.size(); ++i)
      for (Id j = m.b; j < prefix.size(); ++j)
        if (old[i] == prefix[j]) {
          bool adjacent = i == m.a && j == m.b;
          visit({i + 1, j + 1, m.mass + 1, m.neighbors + adjacent,
                 adjacent ? m.width + 1 : 1, 0});
        }
  }
};

Words word(Id index) {
  Words result;
  while (index > 1) {
    result.push_back(1 + (index % 2));
    index /= 2;
  }
  return result;
}

void paths() {
  for (Id a = 2; a < 128; ++a)
    for (Id b = 2; b < 128; ++b) {
      auto old = word(a), newer = word(b);
      Trace trace(old);
      for (Id x : newer) {
        trace.add(x);
        auto prefix = Span(newer).first(trace.cut());
        Exhaust brute{old, prefix};
        brute.visit({});
        require(trace.anchor().key() == brute.winner.key(),
                "Wrong ordered alignment");
        Id width = 0;
        std::vector<Id> origins;
        for (Id w = 1; w <= prefix.size(); ++w) {
          std::vector<Id> matched;
          for (Id i = w; i <= old.size(); ++i)
            if (std::ranges::equal(Span(old).subspan(i - w, w), prefix.last(w)))
              matched.push_back(i);
          if (!matched.empty()) {
            width = w;
            origins = matched;
          }
        }
        require(width == trace.literal.width, "Wrong uninterrupted width");
        if (width) {
          auto closest = std::ranges::min_element(
              origins, {}, [&](Id p) { return distance(p, trace.cut()); });
          require(trace.literal.first == origins.front() &&
                      trace.literal.last == origins.back() &&
                      trace.literal.near == *closest,
                  "Wrong uninterrupted origin");
        }
        bool equal = prefix.size() <= old.size() &&
                     std::ranges::equal(Span(old).first(prefix.size()), prefix);
        require(equal == (trace.state() == 0), "Wrong visible-change flag");
      }
    }
}

void recall() {
  for (Id a = 1; a < 128; ++a)
    for (Id b = 1; b < 128; ++b) {
      auto prior = word(a), newer = word(b);
      auto literal = take(newer, 0);
      for (Id gap = 0; gap <= horizon + 1; ++gap) {
        auto key = recipe(literal, prior, gap);
        require(spell(key, prior) == literal,
                "Donor failed to reconstruct itself");
        auto longer = prior;
        longer.push_back(0);
        longer.insert(longer.end(), newer.begin(), newer.end());
        require(recipe(literal, longer, gap) == key, "Training crossed End");
      }
    }
  Reply r{10, 20, 30, 0};
  Words tail{5, 6, 20, 30}, other{11, 12, 13, 14, 15, 16, 17};
  Reply key{10, marker + 2, marker + 3, marker + 4, marker + 5, marker + 6};
  require(recipe(r, tail, 1) == key, "Did not find a joint return");
  require(spell(key, other) == Reply{10, 13, 14, 15, 16, 17},
          "Stopped at donor End");
  require(spell(key, Words{4}) == Reply{10, 0}, "Ignored recipient End");
}

template <class Key> Id direct(const std::vector<Nominee> &votes, Key key) {
  using Item = decltype(key(votes.front()));
  std::map<Item, Id> counts;
  for (auto &v : votes)
    ++counts[key(v)];
  Id p = missing, best = 0;
  for (auto &v : votes)
    if (auto n = counts[key(v)]; n > best || (n == best && v.p < p)) {
      p = v.p;
      best = n;
    }
  return p;
}

void ballots() {
  for (Id code = 0; code < 4096; ++code) {
    std::vector<Nominee> choices;
    for (Id i = 0; i < 6; ++i) {
      Id item = (code >> (2 * i)) & 3;
      choices.push_back({{item / 2 + 1, item % 2 + 1, 0}, 6 - i});
    }
    auto actual = tally(choices);
    require(actual.whole.p == direct(choices, [](auto &v) { return v.key; }),
            "Whole vote");
    for (Id j = 0; j < horizon; ++j) {
      auto p = direct(choices, [&](auto &v) { return v.key[j]; });
      Id x = std::ranges::find(choices, p, &Nominee::p)->key[j];
      std::erase_if(choices, [&](auto &v) { return v.key[j] != x; });
    }
    Id first = std::ranges::min_element(choices, {}, &Nominee::p)->p;
    require(actual.column.p == first, "Sequential vote");
  }
}

void exchanges() {
  Words older{8, 2, 3, 4, 7}, newer{8, 2, 5, 6, 4, 7};
  require(exchange(older, newer, 2, 2, 2) == 1, "Missed variable exchange");
  require(!exchange(older, newer, 2, 2, 1), "Premature right anchor");
  Words ambiguous{8, 2, 3, 4, 7, 4, 7};
  require(!exchange(ambiguous, newer, 2, 2, 2), "Admitted ambiguous exchange");
  Phrase x{3}, y{5, 6}, z{11};
  Edges edge{8, 2, 4, 7};
  std::array<Observation, 4> sites{{{x, z, 1, edge, 0},
                                    {x, z, 2, edge, 0},
                                    {y, z, 3, edge, 1},
                                    {y, z, 4, edge, 1}}};
  auto probe = Span(newer).first(4);
  auto q = ask_about(sites, older, probe, 2, 2);
  auto a = q.support[0];
  require(!a.direct && a.pivots == 1 && a.forward == 1 && !a.backward &&
              a.placed == 1 && a.shared == 1 && !a.reversed &&
              a.double_support == 1,
          "Incorrect inference from two arms");
  sites[2].page = 1;
  sites[3].page = 2;
  require(!ask_about(sites, older, probe, 2, 2).support[0].double_support,
          "Four pages required");
  sites[1].page = sites[3].page = 1;
  require(!ask_about(sites, older, probe, 2, 2).support[0].pivots,
          "Two pages required");
}

void local() {
  Words old{1, 2, 3, 4, 1, 2, 3, 6}, now{1, 7, 8, 3, 4, 1};
  Trace trace(old);
  for (Id w : now)
    trace.add(w);
  auto x = again(old, now, trace);
  require(x.valid() && x.neighbors == 2 && x.x == 1 && x.y == 2 &&
              x.moved == Reply{7, 8, 3, 6, 0},
          "A local earlier change was lost");
}
} // namespace

int main() try {
  paths();
  recall();
  ballots();
  exchanges();
  local();
  std::cout << "All direct checks passed\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
