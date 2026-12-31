// Count possible prefix pairs at each successive position. The product
// below is the cardinality of a Cartesian product, recalculated after
// removing offers that failed to survive a preceding column.
#include "../choice.hpp"
#include "../offer.hpp"
#include <iostream>
#include <numeric>

namespace columns {
using namespace mutual;
enum Count {
  pair_count,
  alignment_count,
  literal_count,
  alignment_only,
  literal_only
};

struct Support {
  Id g = 0, d = 0;

  uint64_t count(Count rule) const {
    if (rule == alignment_only)
      return g;
    if (rule == literal_only)
      return d;
    if (!d || !g)
      return 0;
    if (rule == alignment_count)
      return g;
    if (rule == literal_count)
      return d;
    return uint64_t(g) * d;
  }
};

struct Choice {
  Id g = 0, d = 0, depth = 0, candidates = 0, maxima = 0, kept_g = 0,
     kept_d = 0;
};
using Table = std::unordered_map<Reply, Support, opening::Hash>;
struct Study {
  const Collection &c;
  Table scores;
  std::vector<Id> gs, ds;
  std::vector<Reply> literal;

  explicit Study(const Collection &x) : c(x) { scores.reserve(x.h.a + x.h.g); }

  Choice vote(Count rule, Id columns = horizon, bool outside = true,
              bool flip = false) {
    Choice result;
    bool use_g = rule != literal_only, use_d = rule != alignment_only;
    gs.resize(use_g ? c.h.g : 0);
    std::iota(gs.begin(), gs.end(), 0);
    ds.clear();
    literal.clear();
    if (use_d)
      for (Id i = 0; i < c.h.a; ++i) {
        auto &x = c.a[i];
        if (!outside || x.outside != missing)
          ds.push_back(i);
        literal.push_back(flip ? reverse(x.words) : x.words);
      }
    for (Id k = 1; k <= columns; ++k) {
      auto key = [&](Reply r) {
        std::fill(r.begin() + k, r.end(), 0u);
        return r;
      };
      scores.clear();
      for (Id j : gs)
        ++scores[key(c.g[j].words)].g;
      for (Id i : ds)
        ++scores[key(literal[i])].d;
      uint64_t largest = 0;
      Id selected = 0;
      for (auto &[p, s] : scores) {
        auto v = s.count(rule);
        if (!v)
          continue;
        result.candidates += (k == 1);
        if (v > largest) {
          selected = 0;
          largest = v;
        }
        selected += v == largest;
      }
      if (!largest)
        break;
      if (k == 1)
        result.maxima = selected;
      // Matching the whole prefix also fixes the labels of all earlier
      // positions. Tied branches compete together in the next column.
      std::erase_if(gs, [&](Id i) {
        return scores.at(key(c.g[i].words)).count(rule) < largest;
      });
      std::erase_if(ds, [&](Id i) {
        return scores.at(key(literal[i])).count(rule) < largest;
      });
      result.depth = k;
    }
    result.kept_g = gs.size();
    result.kept_d = ds.size();
    if (use_g) {
      probe::Support best;
      for (Id j : gs)
        if (c.g[j].support.better(best)) {
          best = c.g[j].support;
          result.g = c.h.a + j;
        }
      require(best.n, "No selected alignment");
    }
    if (use_d && result.depth) {
      Id first = missing;
      for (Id i : ds) {
        auto at = outside ? c.a[i].outside : c.a[i].first;
        if (at < first) {
          first = at;
          result.d = i;
        }
      }
      require(first != missing, "No selected suffix");
    }
    return result;
  }
};

struct Record {
  Id number, depth, candidates, maxima, g, d;
  std::array<Id, 15> labels;
};
static_assert(sizeof(Record) == 84);

Record all(const Collection &c) {
  Study s(c);
  auto g = s.vote(alignment_only), a = s.vote(literal_only, horizon, false),
       d = s.vote(literal_only);
  auto pair = s.vote(pair_count), left = s.vote(alignment_count),
       right = s.vote(literal_count);
  auto once = s.vote(pair_count, 1), any = s.vote(pair_count, horizon, false),
       back = s.vote(pair_count, horizon, true, true);
  return {c.h.number,
          pair.depth,
          pair.candidates,
          pair.maxima,
          pair.kept_g,
          pair.kept_d,
          {g.g, a.d, d.d, pair.g, pair.d, left.g, left.d, right.g, right.d,
           once.g, once.d, any.g, any.d, back.g, back.d}};
}

void write(const Path &file, const Path &dest) {
  std::ifstream in(file, std::ios::binary);
  in.exceptions(std::ios::badbit | std::ios::failbit);
  Binary out(dest);
  Collection c;
  size_t n = 0, shared = 0, multiple = 0;
  while (c.read(in)) {
    auto result = all(c);
    out.add(result);
    ++n;
    shared += result.depth != 0;
    multiple += result.maxima >= 2;
  }
  out.close();
  std::cout << n << " cuts " << shared << " shared first " << multiple
            << " tied first\n";
}
} // namespace columns

int main(int argc, char **argv) try {
  prose::require(argc == 3, "Expected offers and output table");
  columns::write(argv[1], argv[2]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
