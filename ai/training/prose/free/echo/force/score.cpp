// Count paired effects after all decisions have been sealed.
#include "counts.hpp"
#include <cmath>
#include <iomanip>
#include <iostream>
#include <map>

namespace {
using namespace force;
Observation measure(const Trial &t, Id which, Id rule, Span left) {
  auto &p = t.proposal[rule];
  bool applied = p.accepted & (1u << which);
  Id width = which >= NW ? 1 : 6 - t.h;
  Part goal{};
  std::copy_n(left.begin(), std::min<size_t>(width, left.size()), goal.begin());
  auto same = [&](Part a, Part b) {
    return std::equal(a.begin(), a.begin() + width, b.begin());
  };
  auto a = t.ordinary[which];
  auto b = applied ? p.words : a;
  return {bool(p.distance),
          applied,
          left.size() >= width,
          same(b, goal),
          same(a, goal),
          !same(a, b),
          bool(p.distance) && same(p.words, goal)};
}

constexpr std::array strata{"clear_plain",
                            "plain",
                            "sparse",
                            "marker",
                            "alphabetic_clear",
                            "head",
                            "disjoint_targets",
                            "collision",
                            "conflict",
                            "single",
                            "seen",
                            "partial",
                            "exact_only",
                            "near_only",
                            "both",
                            "intact",
                            "other_interval",
                            "varied",
                            "no_intact",
                            "no_intact_clear"};
constexpr std::array methods{Copy, Exact, First};
// Isolate the displacement question while retaining the same earlier G.
struct Side {
  Id n = 0, plus = 0, minus = 0;
  void add(Observation o) {
    ++n;
    plus += o.net() > 0;
    minus += o.net() < 0;
  }
  int64_t net() const { return int64_t(plus) - minus; }
};
struct Pairs {
  Side exact, near;
};
struct Matches {
  std::map<Reply, Pairs> seen;
  void add(const Trial &t, Observation copy) {
    if (!copy.changed)
      return;
    bool a = t.proposal[Exact].distance;
    bool b = t.proposal[Near].distance;
    if (a == b)
      return;
    Pairs &p = seen[t.g];
    (a ? p.exact : p.near).add(copy);
  }
  void write(std::ostream &out) const {
    Id n = 0, wins = 0, losses = 0, above = 0, below = 0;
    Side exact, near;
    double equal = 0;
    for (auto &[g, p] : seen) {
      auto a = p.exact, b = p.near;
      if (!a.n || !b.n)
        continue;
      ++n;
      auto change = a.net() * b.n - b.net() * a.n;
      wins += change > 0;
      losses += change < 0;
      above += a.net() > 0;
      below += a.net() < 0;
      equal += double(a.net()) / a.n - double(b.net()) / b.n;
      exact.n += a.n;
      exact.plus += a.plus;
      exact.minus += a.minus;
      near.n += b.n;
      near.plus += b.plus;
      near.minus += b.minus;
    }
    out << '\t' << n << '\t' << wins << '\t' << losses << '\t' << above << '\t'
        << below << '\t' << exact.n << '\t' << exact.plus << '\t' << exact.minus
        << '\t' << near.n << '\t' << near.plus << '\t' << near.minus << '\t';
    if (n)
      out << std::setprecision(10) << 100 * equal / n;
    else
      out << "NA";
    out << '\n';
  }
};

struct Panel {
  Counts main[2 * NW][NR], detail[strata.size()][methods.size()], by_d[31][2];
  Matches same[4];
  Id previous = missing, last_row = missing;
  void add(const Row &r, const Trial &t, Span left, bool alphabetic) {
    for (Id k = 0; k < 2 * NW; ++k) {
      if (t.h == 5 && k < NW)
        continue;
      for (Id method = 0; method < NR; ++method)
        main[k][method].add(r, measure(t, k, method, left));
    }
    Id base = t.h == 3 ? Combined : NW + Combined;
    auto acts = [&](Rule rule) { return t.proposal[rule].distance > 0; };
    bool exact = acts(Exact), near = acts(Near), intact = acts(Intact);
    bool disjoint = last_row != r.id || t.n - previous >= 6 - t.h;
    if (disjoint) {
      previous = t.n;
      last_row = r.id;
    }
    bool clear = r.plain && r.clear;
    const std::array groups{clear,
                            r.plain,
                            !r.plain && !r.marker,
                            r.marker,
                            clear && alphabetic,
                            bool(t.head),
                            disjoint,
                            t.sites > 1,
                            t.distinct > 1,
                            t.sites == 1,
                            acts(Seen),
                            acts(Visible),
                            exact && !near,
                            !exact && near,
                            exact && near,
                            intact,
                            exact && !intact,
                            acts(Varied),
                            !intact,
                            !intact && clear};
    static_assert(groups.size() == strata.size());
    auto copy = measure(t, base, Copy, left);
    for (Id i = 0; i < groups.size(); ++i)
      if (groups[i])
        for (Id j = 0; j < methods.size(); ++j)
          detail[i][j].add(r, measure(t, base, methods[j], left));
    Id d = t.proposal[Copy].distance;
    by_d[d][0].add(r, copy);
    by_d[d][1].add(r, measure(t, base, Exact, left));
    same[0].add(t, copy);
    if (!intact)
      same[1].add(t, copy);
    if (acts(Visible))
      same[2].add(t, copy);
    if (clear)
      same[3].add(t, copy);
  }
  void write(std::ostream &out, std::ostream &matched, Id h, Id overlap) {
    auto name = overlap ? "overlap" : "apart";
    auto line = [&](Id k, Id rule, const std::string &scope, Counts &c) {
      out << h << '\t' << name << '\t' << (k < NW ? "through" : "next") << '\t'
          << sources[k % NW] << '\t' << names[rule] << '\t' << scope;
      c.write(out);
    };
    for (Id k = 0; k < 2 * NW; ++k)
      if (k >= NW || h == 3)
        for (Id rule = 0; rule < NR; ++rule)
          line(k, rule, "all", main[k][rule]);
    Id base = h == 3 ? Combined : NW + Combined;
    for (Id i = 0; i < strata.size(); ++i)
      for (Id j = 0; j < methods.size(); ++j)
        line(base, methods[j], strata[i], detail[i][j]);
    for (Id d = overlap ? 6 - h : 6; d <= (overlap ? 5u : 30u); ++d) {
      std::string scope = "d" + std::to_string(d);
      line(base, Copy, scope, by_d[d][0]);
      line(base, Exact, scope, by_d[d][1]);
    }
    constexpr std::array filters{"all", "no_intact", "partial", "clear_plain"};
    for (Id i = 0; i < filters.size(); ++i) {
      matched << h << '\t' << name << '\t' << filters[i];
      same[i].write(matched);
    }
  }
};

struct Study : References {
  using References::References;
  Panel groups[2][2];
  void run(const Path &data, const Path &results) {
    File<Trial> trials(data);
    for (auto &t : trials.view()) {
      require(t.h == 3 || t.h == 5, "Bad horizon");
      auto [left, alphabetic] = get(t);
      require(t.overlap <= 1, "Bad trial");
      groups[t.h == 5][t.overlap].add(current, t, left, alphabetic);
    }
    std::ofstream out(results / "counts.tsv"), matched(results / "same.tsv");
    out.exceptions(std::ios::badbit | std::ios::failbit);
    matched.exceptions(std::ios::badbit | std::ios::failbit);
    out << "h\tspan\tendpoint\twriter\trule\tscope";
    Counts::header(out);
    matched << "h\tspan\tscope\tcollections\texact_up\texact_down\texact_"
               "positive\texact_negative"
               "\tn_exact\tgains_exact\tlosses_exact\tn_near\tgains_"
               "near\tlosses_near\tdifference_pp\n";
    for (Id i : {0u, 1u})
      for (Id j : {0u, 1u})
        groups[i][j].write(out, matched, 3 + 2 * i, j);
    out.close();
    matched.close();
    std::cout << trials.size() << " replies measured\n";
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 9,
          "Expected base, split, trials, output and four marker IDs");
  std::array<Id, 4> marks;
  for (Id k = 0; k < 4; ++k)
    marks[k] = std::stoul(argv[5 + k]);
  Study study({argv[1], argv[2]}, marks);
  study.run(argv[3], argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
