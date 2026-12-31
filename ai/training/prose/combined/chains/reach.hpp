// Scoring upper bounds only. At every reached author prefix permit either
// issued proposal, with a separate calculation for each allowed set of lengths.
#pragma once
#include "adaptive.hpp"
#include "substitute.hpp"

namespace chains::reach {
constexpr std::array<Id, 3> families{article, unified, additional};
constexpr std::array policies{"one", "six", "mixed", "any"};
enum Which : Id { single, block, mixed, any, fixed, tested, ways };
struct Reach {
  Id real = 0;
  bool end = false;
  void include(const Reach &r, Id k = 0) {
    real = std::max(real, r.real + k);
    end |= r.end;
  }
  void include(const Run &r) { include(Reach{r.real, r.reason == exact}); }
  bool covers(const Reach &r) const {
    return real >= r.real && (!r.end || end);
  }
};
using Possibilities = std::array<Reach, ways>;
using Line = std::array<Possibilities, families.size()>;

struct Hits {
  std::array<Id, ways> counts{};
  Id either = 0, new_nonperiodic = 0, last = missing, pages = 0, next = 0,
     disjoint = 0;
  void add(const Observation &o, const std::array<bool, ways> &hit,
           bool original, Id length) {
    for (Id j = 0; j < ways; ++j)
      counts[j] += hit[j];
    either += hit[single] || hit[block];
    new_nonperiodic += original;
    pages += last != o.page;
    last = o.page;
    if (o.number >= next) {
      ++disjoint;
      next = o.number + length;
    }
  }
};
struct Study {
  Id total;
  std::vector<Line> sites;
  std::array<std::array<std::array<Hits, 3>, targets.size() + 1>,
             families.size()>
      results{};
  std::ofstream sample;
  Study(Id routes, const Path &out)
      : total(routes == modes ? 3 : 2), sample(dest(out, "reach_sample")) {
    sample << "number";
    for (Id group = 0; group < total; ++group)
      for (auto policy : policies)
        sample << '\t' << names[families[group]] << '_' << policy;
    sample << '\n';
  }
  void measure(const std::vector<Runs> &runs,
               const std::vector<Runs> &changes) {
    sites.resize(runs.size());
    for (Id i = runs.size(); i-- > 0;) {
      for (Id g = 0; g < total; ++g) {
        auto family = families[g];
        auto &v = sites[i][g];
        v = {};
        auto &r = runs[i];
        for (Id voice = 0; voice < 2; ++voice) {
          v[single].include(r[mode(family, voice, 0)]);
          v[block].include(r[mode(family, voice, 1)]);
        }
        // The longer initial agreement covers every possible shorter real
        // commitment. Reaching a correct End within this block is separate.
        auto m = std::min(horizon, v[block].real);
        bool closes = v[block].end && m < horizon;
        v[fixed].include(v[single]);
        v[fixed].include(v[block]);
        v[tested] = v[fixed];
        v[single] = {0, closes && !m};
        v[block] = v[mixed] = v[any] = {m, closes};
        if (m) {
          v[single].include(sites[i + 1][g][single], 1);
          v[mixed].include(sites[i + 1][g][mixed], 1);
        }
        if (m == horizon) {
          v[block].include(sites[i + horizon][g][block], horizon);
          v[mixed].include(sites[i + horizon][g][mixed], horizon);
        }
        for (Id k = 1; k <= m; ++k)
          v[any].include(sites[i + k][g][any], k);
        if (family != article) {
          Id first = adaptive::policies * (family - unified);
          for (Id k = 0; k < adaptive::policies; ++k) {
            auto a = changes[i][first + k];
            if ((k == adaptive::first_column || k == adaptive::first_whole ||
                 k == adaptive::once) &&
                !v[mixed].covers({a.real, a.reason == exact}))
              throw std::runtime_error(
                  "One or six failed to cover an issued path");
            v[tested].include(a);
          }
        }
        if (!v[any].covers(v[tested]) || !v[any].covers(v[mixed]) ||
            !v[mixed].covers(v[single]) || !v[mixed].covers(v[block]) ||
            !v[mixed].covers(v[fixed]) ||
            (v[any].end && i + 1 + v[any].real != runs.size()))
          throw std::runtime_error("Reachability bound failed");
      }
    }
  }
  // Enter only opportunities with at least one successful path. The counts
  // of all eligible openings are shared with the fixed choices.
  void take(Span row, const Observation &o, bool audit) {
    if (audit)
      sample << o.number;
    for (Id g = 0; g < total; ++g) {
      auto &v = sites[o.cut][g];
      if (audit)
        for (Id k = 0; k < policies.size(); ++k)
          sample << '\t' << v[k].real << '.' << v[k].end;
      auto record = [&](Id t, bool terminal) {
        Id length = terminal ? o.remaining : targets[t];
        bool fresh = o.source.length() < length;
        bool novel = fresh && !cycle(row, o.cut, length);
        if (g == 0 && (novel || (fresh && terminal)))
          throw std::runtime_error("Direct writer escaped the overlap bound");
        std::array<bool, ways> hits{};
        for (Id k = 0; k < ways; ++k)
          hits[k] = terminal ? v[k].end : v[k].real >= length;
        auto &counts = results[g][t];
        counts[0].add(o, hits, novel, length + terminal);
        if (o.clear)
          counts[1].add(o, hits, novel, length + terminal);
        if (fresh)
          counts[2].add(o, hits, novel, length + terminal);
      };
      for (Id t = 0; t < targets.size() && targets[t] <= v[any].real; ++t)
        record(t, false);
      if (v[any].end)
        record(targets.size(), true);
    }
    if (audit)
      sample << '\n';
  }
  void publish(const Path &out, const Summary &totals,
               const adaptive::Study &common) {
    sample.close();
    auto table = dest(out, "reach");
    table << "family\th\tgroup\tavailable\tfixed\ttested\tone\tsix\teither\tmix"
             "ed\tany\tnew_nonperiodic\tarticles\tdisjoint\n";
    constexpr std::array groups{"all", "clear", "absent"};
    for (Id g = 0; g < total; ++g) {
      for (Id t = 0; t <= targets.size(); ++t) {
        bool terminal = t == targets.size();
        auto h = terminal ? "End" : std::to_string(targets[t]);
        std::array<Id, 3> den{totals.cuts, common.clear, common.fresh};
        if (!terminal) {
          auto &a = totals.groups[t].real;
          den = {a.count, a.clear, a.pools[0]};
        }
        for (Id k = 0; k < 3; ++k) {
          auto &x = results[g][t][k];
          auto &n = x.counts;
          table << names[families[g]] << '\t' << h << '\t' << groups[k];
          for (Id field :
               {den[k], n[fixed], n[tested], n[single], n[block], x.either,
                n[mixed], n[any], x.new_nonperiodic, x.pages, x.disjoint})
            table << '\t' << field;
          table << '\n';
        }
      }
    }
  }
};
} // namespace chains::reach
