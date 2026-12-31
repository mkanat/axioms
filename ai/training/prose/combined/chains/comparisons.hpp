#pragma once
#include "counts.hpp"

namespace chains {
struct Direction {
  Id up = 0, down = 0, page = missing, wins = 0, losses = 0;
  int pending = 0;
  std::vector<int> positives;
  void finish() {
    if (pending > 0) {
      ++up;
      positives.push_back(pending);
    }
    if (pending < 0)
      ++down;
    pending = 0;
  }
  void event(Id id, bool better) {
    if (id != page) {
      finish();
      page = id;
    }
    wins += better;
    losses += !better;
    pending += better ? 1 : -1;
  }
  void show(std::ostream &out) {
    finish();
    std::ranges::sort(positives, std::greater{});
    auto net = int(wins) - int(losses);
    for (Id i = 0; i < 10 && i < positives.size(); ++i)
      net -= positives[i];
    out << '\t' << wins << '\t' << losses << '\t' << up << '\t' << down << '\t'
        << net;
  }
};

struct Contest {
  Id from, to;
  struct Pair {
    Direction all, clear, fresh;
    void change(const Observation &o, bool absent, bool won) {
      all.event(o.page, won);
      if (o.clear)
        clear.event(o.page, won);
      if (absent)
        fresh.event(o.page, won);
    }
  };
  std::array<Pair, targets.size() + 1> by_h;
};

struct Changes {
  std::vector<Contest> contests;
  Id cleared = 0, absent = 0;
  std::array<Id, modes> clear_end{}, absent_end{};
  explicit Changes(Id total) {
    auto compare = [&](Id i, Id j) { contests.push_back({i, j, {}}); };
    for (Id m = 0; m < total / 4; ++m)
      for (Id k = 0; k < 2; ++k) {
        // Same decision rule, different commitment.
        compare(mode(m, k, 1), mode(m, k, 0));
        // Whole vs column, same stride.
        compare(mode(m, 0, k), mode(m, 1, k));
      }
    for (Id side = 0; side < 4; ++side) {
      auto change = [&](Id a, Id b) { compare(4 * a + side, 4 * b + side); };
      change(one, strong);
      change(one, article);
      change(article, guarded);
      change(one, unified);
      change(article, unified);
      change(strong, unified);
      change(guarded, unified);
      if (total == modes) {
        change(one, additional);
        change(strong, additional);
        change(article, additional);
        change(guarded, additional);
        change(unified, additional);
      }
    }
  }
  void take(const Observation &o, const Runs &answers, Id total) {
    Id minimum = missing, maximum = 0, stops = 0;
    bool fresh = o.remaining > o.source.length();
    cleared += o.clear;
    absent += fresh;
    std::array<Id, modes> amounts;
    for (Id j = 0; j < total; ++j) {
      Id i = 0;
      while (i < targets.size() && answers[j].real >= targets[i])
        ++i;
      amounts[j] = i;
      minimum = std::min(i, minimum);
      maximum = std::max(i, maximum);
      if (answers[j].reason == exact) {
        stops |= 1u << j;
        clear_end[j] += o.clear;
        absent_end[j] += fresh;
      }
    }
    static_assert(modes < 32);
    bool different = stops && stops != (1u << total) - 1;
    if (minimum == maximum && !different)
      return;
    for (auto &p : contests) {
      if (different && (((stops >> p.from) ^ (stops >> p.to)) & 1))
        p.by_h.back().change(o, fresh, (stops >> p.to) & 1);
      Id x = amounts[p.from], y = amounts[p.to];
      if (x == y)
        continue;
      for (Id t = std::min(x, y); t < std::max(x, y); ++t)
        p.by_h[t].change(o, o.source.length() < targets[t], y > x);
    }
  }
  void publish(const Path &out, const Summary &counts) {
    auto data = dest(out, "paired");
    data << "before\tafter\th\tgroup\tavailable\tbase\trecovered\tgains\tlosses"
            "\tarticles_up\tarticles_down\tomit_ten\n";
    for (auto &p : contests) {
      for (Id i = 0; i <= targets.size(); ++i) {
        bool end = i == targets.size();
        auto horizon_label = end ? "End" : std::to_string(targets[i]);
        auto show = [&](Direction &d, std::string_view label, Id eligible,
                        Id before, Id after) {
          require(after + d.losses == before + d.wins && before <= eligible &&
                      after <= eligible,
                  "Unpaired outcomes");
          data << title(p.from) << '\t' << title(p.to) << '\t' << horizon_label
               << '\t' << label << '\t' << eligible << '\t' << before << '\t'
               << after;
          d.show(data);
          data << '\n';
        };
        auto &results = p.by_h[i];
        if (end) {
          show(results.all, "all", counts.cuts, counts.results[p.from].through,
               counts.results[p.to].through);
          show(results.clear, "clear", cleared, clear_end[p.from],
               clear_end[p.to]);
          show(results.fresh, "absent", absent, absent_end[p.from],
               absent_end[p.to]);
          continue;
        }
        auto &g = counts.groups[i];
        auto &a = g.success[p.from], &b = g.success[p.to];
        show(results.all, "all", g.real.count, a.count, b.count);
        show(results.clear, "clear", g.real.clear, a.clear, b.clear);
        show(results.fresh, "absent", g.real.pools[0], a.pools[0], b.pools[0]);
      }
    }
  }
};

struct Follow {
  Id same, other;
  struct Change {
    Id initial = 0, both = 0, first_only = 0, second_only = 0, none = 0;
  };
  std::array<Change, targets.size()> counts{};
};

struct Second {
  std::vector<Follow> trials;
  explicit Second(Id total) {
    auto follow = [&](Id i, Id j) { trials.push_back({i, j, {}}); };
    for (Id side = 0; side < 4; ++side) {
      Id main = 4 * unified + side;
      for (Id m : {one, strong, article}) {
        Id other = 4 * m + side;
        follow(main, other);
        follow(other, main);
      }
      follow(main, main ^ 1); // change only the stride
      follow(main, main ^ 2); // change only the whole or column decision
      if (total == modes) {
        follow(main, 4 * additional + side);
        follow(4 * additional + side, main);
      }
    }
  }
  void take(Id cut, Id remaining, const std::vector<Runs> &runs) {
    if (remaining < 2)
      return;
    for (auto &test : trials) {
      auto r = runs[cut][test.same];
      Id stride = step(test.same);
      if (r.real < stride || remaining <= stride)
        continue;
      auto other = runs[cut + stride][test.other];
      for (Id i = 1; i < targets.size() && targets[i] <= remaining; ++i) {
        Id h = targets[i];
        if (h <= stride)
          continue;
        auto &change = test.counts[i];
        ++change.initial;
        bool a = r.real >= h, b = other.real + stride >= h;
        change.both += a && b;
        change.first_only += a && !b;
        change.second_only += b && !a;
        change.none += !a && !b;
      }
    }
  }
  void publish(const Path &out, const Summary &counts) {
    auto data = dest(out, "reopen");
    data << "first\tsecond\th\tavailable\tinitial_match\tboth\tcontinue_"
            "only\tswitch_only\tneither\n";
    for (auto &trial : trials)
      for (Id i = 1; i < targets.size(); ++i) {
        Id h = targets[i];
        if (h <= step(trial.same))
          continue;
        auto &r = trial.counts[i];
        auto &t = counts.groups[i];
        require(r.initial == r.both + r.first_only + r.second_only + r.none &&
                    r.both + r.first_only == t.success[trial.same].count,
                "Bad conditional totals");
        data << title(trial.same) << '\t' << title(trial.other) << '\t' << h
             << '\t' << t.real.count << '\t' << r.initial << '\t' << r.both
             << '\t' << r.first_only << '\t' << r.second_only << '\t' << r.none
             << '\n';
      }
  }
};
} // namespace chains
