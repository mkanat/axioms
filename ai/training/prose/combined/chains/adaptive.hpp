// Compare decisions about the length of a commitment. These writers use only
// the two existing proposals at each opening they actually reach.
#pragma once
#include "comparisons.hpp"

namespace chains::adaptive {
enum Policy : Id {
  first_column,
  first_whole,
  shared_column,
  shared_whole,
  once,
  end,
  policies
};
constexpr std::array rules{"first_column", "first_whole", "shared_column",
                           "shared_whole", "once",        "end"};
constexpr Id alternatives = 2 * policies;
static_assert(alternatives <= modes);
constexpr Id parent(Id j) { return unified + j / policies; }
inline std::string label(Id j) {
  return std::string(names[parent(j)]) + "_" + rules[j % policies];
}
constexpr Id same(const Reply &w, const Reply &c) {
  Id k = 0;
  while (k < horizon && w[k] == c[k])
    ++k;
  return k;
}

// A fresh End can interrupt the current commitment. Compare at the new
// opening only after accepting every previous position in this block.
inline Run stop_at_end(Span row, Id cut, Id j,
                       const std::vector<Answers> &answers,
                       const std::vector<Runs> &later) {
  Id voice = writer(parent(j), 0);
  auto &a = answers[cut][voice];
  if (a[0] == missing)
    return {0, pass};
  Id k = 0;
  for (; k < horizon; ++k) {
    if (k) {
      auto again = answers[cut + k][voice][0];
      if (again != missing && bool(again) != bool(a[k]))
        break;
    }
    if (cut + 1 + k == row.size())
      return {k, a[k] ? late : exact};
    if (!a[k])
      return {k, early};
    if (row[cut + 1 + k] != a[k])
      return {k, wrong};
  }
  auto next = later[cut + k][j];
  return {k + next.real, next.reason};
}

inline void backward(Span row, Id cut, Id m,
                     const std::vector<Answers> &answers,
                     const std::vector<Runs> &fixed,
                     std::vector<Runs> &result) {
  auto &w = answers[cut][writer(m, 0)], &c = answers[cut][writer(m, 1)];
  Id n = same(w, c), first = policies * (m - unified);
  auto &r = result[cut];
  for (Id variant = first_column; variant <= shared_whole; ++variant) {
    Id j = first + variant;
    Id keep = n ? (variant < shared_column ? horizon : n) : 1;
    auto &a = n || variant % 2 ? w : c;
    r[j] = follow(row, cut, a, keep, result, j);
  }
  r[first + once] = follow(row, cut, c, 1, fixed, mode(m, 0, 1));
  r[first + end] = stop_at_end(row, cut, first + end, answers, result);
}

// Direct calculation for the same openings. Retain a block until a rule
// requires asking again or an answer or passage ends.
inline Run forward(Span row, Id start, Id j,
                   const std::vector<Answers> &answers) {
  Id p = start, m = parent(j), choice = j % policies;
  for (;;) {
    auto &w = answers[p][writer(m, 0)], &c = answers[p][writer(m, 1)];
    bool take_column = false;
    Id n = horizon;
    if (choice == once && p == start) {
      take_column = true;
      n = 1;
    }
    if (choice < once) {
      if (w[0] != c[0]) {
        take_column = choice == first_column || choice == shared_column;
        n = 1;
      } else if (choice == shared_column || choice == shared_whole) {
        n = std::mismatch(w.begin(), w.end(), c.begin()).first - w.begin();
      }
    }
    auto &a = take_column ? c : w;
    if (a[0] == missing)
      return {p - start, pass};
    for (Id k = 0; k < n; ++k) {
      if (choice == end && k > 0) {
        auto fresh = answers[p][writer(m, 0)][0];
        if (fresh == 0 && a[k])
          return {p - start, p + 1 == row.size() ? exact : early};
        if (fresh && fresh != missing && !a[k])
          break;
      }
      Id expected = p + 1 == row.size() ? 0 : row[p + 1];
      if (a[k] != expected)
        return {p - start, a[k] ? (expected ? wrong : late) : early};
      if (!expected)
        return {p - start, exact};
      ++p;
    }
  }
}

struct Tallies {
  Id hits = 0, clear = 0, absent = 0, articles = 0, last = missing,
     disjoint = 0, boundary = 0, stops = 0;
  void add(const Observation &o, Id h, bool stopped, bool fresh) {
    ++hits;
    clear += o.clear;
    absent += fresh;
    articles += last != o.page;
    last = o.page;
    if (o.number >= boundary) {
      ++disjoint;
      boundary = o.number + h;
    }
    stops += stopped;
  }
};
struct Paired {
  Direction all, clear, absent;
  void add(const Observation &o, bool fresh, bool win) {
    all.event(o.page, win);
    if (o.clear)
      clear.event(o.page, win);
    if (fresh)
      absent.event(o.page, win);
  }
};
struct Counts {
  Tallies score;
  std::array<Paired, 2> paired;
  void add(const Observation &o, Id h, bool fresh, bool stop, bool mine,
           bool whole, bool column) {
    if (mine)
      score.add(o, h, stop, fresh);
    if (mine != whole)
      paired[0].add(o, fresh, mine);
    if (mine != column)
      paired[1].add(o, fresh, mine);
  }
};
struct Study {
  Id n;
  std::array<std::array<Counts, targets.size() + 1>, alternatives> counts{};
  std::array<Tallies, 4> ended{};
  Id clear = 0, fresh = 0;
  std::vector<Runs> changed;
  std::ofstream sample;
  Study(Id total, const Path &out)
      : n(total == modes ? alternatives : policies),
        sample(dest(out, "adaptive_sample")) {
    sample << "number";
    for (Id j = 0; j < n; ++j)
      sample << '\t' << label(j);
    sample << '\n';
  }
  void measure(Span row, const std::vector<Answers> &answers,
               const std::vector<Runs> &fixed) {
    changed.resize(row.size());
    for (Id i = row.size(); i-- > 0;) {
      for (Id m = unified; m < unified + n / policies; ++m)
        backward(row, i, m, answers, fixed, changed);
      for (Id j = 0; j < n; ++j) {
        auto a = forward(row, i, j, answers), b = changed[i][j];
        if (a.real != b.real || a.reason != b.reason)
          throw std::runtime_error("Adaptive choices disagree");
      }
    }
  }
  void take(const Observation &o, const Runs &r, bool audit) {
    bool absent = o.remaining > o.source.length();
    fresh += absent;
    clear += o.clear;
    if (audit)
      sample << o.number;
    for (Id j = 0; j < n; ++j) {
      auto a = changed[o.cut][j], b = r[mode(parent(j), 0, 1)],
           c = r[mode(parent(j), 1, 0)];
      if (audit)
        sample << '\t' << a.real << '.' << a.reason;
      if (!(j % policies)) {
        Id k = 2 * (j / policies);
        if (b.reason == exact)
          ended[k].add(o, o.remaining + 1, true, absent);
        if (c.reason == exact)
          ended[k + 1].add(o, o.remaining + 1, true, absent);
      }
      bool done = a.reason == exact;
      counts[j].back().add(o, o.remaining + 1, absent, done, done,
                           b.reason == exact, c.reason == exact);
      Id best = std::max({a.real, b.real, c.real});
      for (Id i = 0; i < targets.size() && targets[i] <= best; ++i) {
        auto h = targets[i];
        counts[j][i].add(o, h, o.source.length() < h, done, a.real >= h,
                         b.real >= h, c.real >= h);
      }
    }
    if (audit)
      sample << '\n';
  }
  void publish(const Path &out, const Summary &totals) {
    sample.close();
    auto table = dest(out, "adaptive"), pairs = dest(out, "adaptive_pairs");
    table << "writer\th\tavailable\thits\tthrough\tclear\tclear_"
             "hits\tabsent\tabsent_hits\tarticles\tdisjoint\n";
    pairs << "before\tafter\th\tgroup\tavailable\tbase\trecovered\tgains\tlosse"
             "s\tarticles_up\tarticles_down\tomit_ten\n";
    for (Id j = 0; j < n; ++j) {
      Id k = j % policies;
      Id opening = (k == first_column || k == shared_column || k == once)
                       ? mode(parent(j), 1, 0)
                       : mode(parent(j), 0, 1);
      auto success = counts[j].back().score.hits;
      auto &initial = counts[j][0].score;
      auto &first = totals.groups[0].success[opening];
      require(initial.hits == first.count &&
                  initial.hits + success - initial.stops ==
                      first.count + totals.results[opening].through -
                          first.ended,
              "First decision mismatch");
      for (Id t = 0; t <= targets.size(); ++t) {
        bool terminal = t == targets.size();
        auto &c = counts[j][t];
        auto &s = c.score;
        auto h = terminal ? "End" : std::to_string(targets[t]);
        Id eligible = terminal ? totals.cuts : totals.groups[t].real.count;
        Id cleaned = terminal ? clear : totals.groups[t].real.clear;
        Id newer = terminal ? fresh : totals.groups[t].real.pools[0];
        table << label(j) << '\t' << h << '\t' << eligible << '\t' << s.hits
              << '\t' << s.hits + success - s.stops << '\t' << cleaned << '\t'
              << s.clear << '\t' << newer << '\t' << s.absent << '\t'
              << s.articles << '\t' << s.disjoint << '\n';
        for (Id v = 0; v < 2; ++v) {
          Id previous = mode(parent(j), v, 1 - v);
          auto show = [&](Direction &d, std::string_view group, Id amount,
                          Id prior, Id after) {
            require(after + d.losses == prior + d.wins &&
                        std::max(prior, after) <= amount,
                    "Adaptive totals disagree");
            pairs << title(previous) << '\t' << label(j) << '\t' << h << '\t'
                  << group << '\t' << amount << '\t' << prior << '\t' << after;
            d.show(pairs);
            pairs << '\n';
          };
          auto &d = c.paired[v];
          if (terminal) {
            auto &a = ended[2 * (j / policies) + v];
            show(d.all, "all", eligible, a.hits, s.hits);
            show(d.clear, "clear", cleaned, a.clear, s.clear);
            show(d.absent, "absent", newer, a.absent, s.absent);
          } else {
            auto &a = totals.groups[t].success[previous];
            show(d.all, "all", eligible, a.count, s.hits);
            show(d.clear, "clear", cleaned, a.clear, s.clear);
            show(d.absent, "absent", newer, a.pools[0], s.absent);
          }
        }
      }
    }
  }
};
} // namespace chains::adaptive
