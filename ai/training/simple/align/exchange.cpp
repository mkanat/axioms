// Read the previously shuffled, unpaired piles and the decisions, never
// the ordering keys. Look for exchanges between unique positions.
#include "align.hpp"
#include <map>
#include <set>
#include <tuple>
using namespace articles;
namespace {
using Table = std::map<Id, Id>;
struct Support {
  Id x, y, a, b, q;
  int offset;
};
struct Link {
  Id x, y, count, anchors;
};
struct Best {
  Id count = 0, other = 0;
  void vote(Id n, Id candidate) {
    if (n > count) {
      count = n;
      other = candidate;
    } else if (n == count)
      other = 0;
  }
};
struct Observation {
  std::vector<Support> items;
  void add(Id x, Id y, Id a, Id b, Id q, int offset) {
    items.push_back({x, y, a, b, q, offset});
  }
  Table select(Id minimum, int fold, Id anchors, const Path &destination = {}) {
    // A row pair contributes a single vote to each unique exchange.
    std::ranges::sort(items, {}, [](const Support &s) {
      return std::tuple{s.x, s.y, s.q, s.a, s.b, s.offset};
    });
    std::vector<Link> candidate;
    std::map<Id, Best> xbest, ybest;
    for (size_t i = 0; i < items.size();) {
      Id x = items[i].x, y = items[i].y, n = 0, last = none;
      std::set<Id> seen;
      while (i < items.size() && items[i].x == x && items[i].y == y) {
        const auto &s = items[i++];
        if (fold >= 0 && int(s.q % 2) != fold)
          continue;
        if (s.q != last)
          ++n;
        last = s.q;
        seen.insert(s.a);
      }
      if (n >= minimum && seen.size() >= anchors) {
        candidate.push_back({x, y, n, Id(seen.size())});
        xbest[x].vote(n, y);
        ybest[y].vote(n, x);
      }
    }
    Table pair;
    for (auto c : candidate) {
      if (xbest[c.x].other == c.y && ybest[c.y].other == c.x)
        pair.emplace(c.x, c.y);
    }
    if (!destination.empty()) {
      std::ofstream f(destination);
      f.exceptions(std::ios::badbit | std::ios::failbit);
      for (auto c : candidate) {
        auto it = pair.find(c.x);
        if (it != pair.end() && it->second == c.y)
          f << c.x << '\t' << c.y << '\t' << c.count << '\t' << c.anchors
            << '\n';
      }
      f.close();
      std::ofstream e(destination.string() + ".support");
      e.exceptions(std::ios::badbit | std::ios::failbit);
      for (auto s : items) {
        auto it = pair.find(s.x);
        if (it != pair.end() && it->second == s.y)
          e << s.x << '\t' << s.y << '\t' << s.q << '\t' << s.a << '\t' << s.b
            << '\t' << s.offset << '\n';
      }
      e.close();
      std::cout << destination.stem().string() << ' ' << items.size()
                << " observations, " << candidate.size() << " candidates, "
                << pair.size() << " exchanges\n"
                << std::flush;
    }
    return pair;
  }
};

struct Position {
  static constexpr Id twice = width;
  std::vector<Id> at;
  explicit Position(Id n) : at(n, none) {}
  void set(const Row &r) {
    for (Id i = 0; i < r.size(); ++i) {
      if (!r[i] || r.text[i] & numeric)
        continue;
      auto &p = at[r[i]];
      p = p == none ? i : twice;
    }
  }
  void clear(const Row &r) {
    for (auto w : r.text)
      at[w & form] = none;
  }
  bool unique(Id w) const { return at[w] < twice; }
  bool exclusive(Id w, const Position &other) const {
    return unique(w) && other.at[w] == none;
  }
};

std::vector<Decisions> read(const Path &file, Id n) {
  std::vector<Decisions> out(n);
  std::ifstream input(file, std::ios::binary);
  require(bool(input.read(reinterpret_cast<char *>(out.data()),
                          n * sizeof(Decisions))) &&
              input.peek() == EOF,
          "Incomplete decisions");
  return out;
}

struct Study {
  Rows ordinary, simple;
  std::vector<Decisions> left, right;
  Position x, y;
  explicit Study(const Path &dir)
      : ordinary(dir / "public" / "en", false),
        simple(dir / "public" / "simple", false),
        left(read(dir / "out" / "visible.en", ordinary.size())),
        right(read(dir / "out" / "visible.simple", simple.size())),
        x(std::max(ordinary.vocabulary, simple.vocabulary) + 1),
        y(x.at.size()) {}

  template <class F> void each(F visit) {
    Id matched = 0;
    for (Id j = 0; j < simple.size(); ++j) {
      const auto &v = right[j].vote[places];
      if (v.ties != 1 || v.best >> 24 < 2 ||
          !left[v.row].vote[places].unique_for(j))
        continue;
      const auto &a = ordinary[v.row], &b = simple[j];
      x.set(a);
      y.set(b);
      visit(a, b, j);
      x.clear(a);
      y.clear(b);
      ++matched;
    }
    std::cout << matched << " strict training matches\n";
  }
  void offsets(const Row &a, const Row &b, Id j, Id l, Id r, int sign,
               Observation &record) {
    for (int d = -3; d <= 3; ++d) {
      int i1 = int(l) + d, i2 = int(r) + d * sign;
      if (!d || i1 < 0 || i2 < 0 || i1 >= int(a.size()) || i2 >= int(b.size()))
        continue;
      auto u = a[i1], v = b[i2];
      if (x.exclusive(u, y) && y.exclusive(v, x))
        record.add(u, v, a[l], b[r], j, d);
    }
  }
  void initial(const Path &out) {
    Observation same, reverse;
    each([&](const Row &a, const Row &b, Id j) {
      for (auto o : a.first) {
        auto w = o.value & form;
        if (!x.unique(w) || !y.unique(w))
          continue;
        offsets(a, b, j, o.at, y.at[w], 1, same);
        offsets(a, b, j, o.at, y.at[w], -1, reverse);
      }
    });
    same.select(3, -1, 2, out / "direct");
    reverse.select(3, -1, 2, out / "reflected");
    reverse.items.clear();
    // Never let a current paragraph supply its own new alignment origin.
    std::array<Table, 2> opposite_fold{same.select(2, 1, 2),
                                       same.select(2, 0, 2)};
    each([&](const Row &a, const Row &b, Id j) {
      const auto &prior = opposite_fold[j % 2];
      for (auto o : a.first) {
        auto w = o.value & form;
        if (!x.exclusive(w, y))
          continue;
        auto u = prior.find(w);
        if (u != prior.end() && y.exclusive(u->second, x))
          offsets(a, b, j, o.at, y.at[u->second], 1, same);
      }
    });
    same.select(3, -1, 2, out / "twice");
  }
  void anywhere(const Path &out) {
    Observation co;
    // A word with fewer than three distinct supporting articles cannot
    // reach the three-article criterion for a pair. Preselect these words
    // only to reduce memory, before examining any pair proposals.
    std::vector<Id> n(x.at.size()), m(x.at.size());
    each([&](const Row &a, const Row &b, Id) {
      for (auto o : a.first) {
        Id w = o.value & form;
        n[w] += x.exclusive(w, y);
      }
      for (auto o : b.first) {
        Id w = o.value & form;
        m[w] += y.exclusive(w, x);
      }
    });
    each([&](const Row &a, const Row &b, Id j) {
      for (auto l : a.first) {
        Id u = l.value & form;
        if (n[u] < 3 || !x.exclusive(u, y))
          continue;
        for (auto r : b.first) {
          Id v = r.value & form;
          if (m[v] >= 3 && y.exclusive(v, x))
            co.add(u, v, 0, 0, j, 0);
        }
      }
    });
    co.select(3, -1, 0, out / "anywhere");
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 3, "Expected training directory and output");
  Study train(argv[1]);
  train.initial(argv[2]);
  train.anywhere(argv[2]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
