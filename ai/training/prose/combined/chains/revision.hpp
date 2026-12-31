// Locate the first consequential difference after reopening once per Mass.
#pragma once
#include "../rule.hpp"
#include "counts.hpp"

namespace chains {
struct Revision {
  File<uint8_t> whole, column;
  static constexpr Id origins = combined::options;
  struct Sign {
    Id win = 0, loss = 0;
  };
  using Contrast = std::array<Sign, origins * origins>;
  using ReasonPairs = std::array<Contrast, exact>;
  using Table = std::array<ReasonPairs, horizon>;
  std::array<std::array<Table, targets.size() + 1>, 2> rows{};
  Revision(Source source, Id count)
      : whole(source.table("combined", "six.decisions")),
        column(source.table("combined", "next.decisions")) {
    require(whole.size() == count && column.size() == count,
            "Incomplete source record");
  }
  void take(Id n, const Runs &r) {
    for (Id col = 0; col < 2; ++col) {
      auto a = r[mode(unified, col, 0)], b = r[mode(unified, col, 1)];
      bool ae = a.reason == exact, be = b.reason == exact;
      if (a.real == b.real && ae == be)
        continue;
      Id where = std::min(a.real, b.real);
      Id offer = where % horizon;
      if (!offer)
        throw std::runtime_error("Inconsistent first Mass of a shared choice");
      const auto &records = col ? column : whole;
      Id old = records[n + where - offer], now = records[n + where];
      if (old >= origins || now >= origins)
        throw std::runtime_error("Unknown source");
      auto add = [&](Id t, bool win) {
        auto failure = win ? b.reason : a.reason;
        if (failure == exact)
          throw std::runtime_error("Conflicting success");
        auto &x = rows[col][t][offer][failure][old * origins + now];
        if (win)
          ++x.win;
        else
          ++x.loss;
      };
      for (Id i = 0; i < targets.size(); ++i) {
        Id h = targets[i];
        if ((a.real >= h) != (b.real >= h))
          add(i, a.real >= h);
      }
      if (ae != be)
        add(targets.size(), ae);
    }
  }
  void publish(const Path &out, const Summary &totals) const {
    auto stream = dest(out, "revision");
    stream << "voice\th\tplace\tfailure\tcommitted\treopened\tgains\tlosses\n";
    constexpr std::array why{"wrong", "early_end", "miss_end", "abstain"};
    for (Id v = 0; v < 2; ++v) {
      Id a = mode(unified, v, 0), b = mode(unified, v, 1);
      for (Id t = 0; t <= targets.size(); ++t) {
        bool terminal = t == targets.size();
        std::string cutoff = terminal ? "End" : std::to_string(targets[t]);
        Id wins = 0, losses = 0;
        for (Id k = 1; k < horizon; ++k)
          for (Id reason = 0; reason < exact; ++reason)
            for (Id code = 0; code < origins * origins; ++code) {
              const auto &x = rows[v][t][k][reason][code];
              if (!x.win && !x.loss)
                continue;
              wins += x.win;
              losses += x.loss;
              stream << voices[v] << '\t' << cutoff << '\t' << k + 1 << '\t'
                     << why[reason] << '\t' << combined::labels[code / origins]
                     << '\t' << combined::labels[code % origins] << '\t'
                     << x.win << '\t' << x.loss << '\n';
            }
        auto count = [&](Id j) {
          return terminal ? totals.results[j].through
                          : totals.groups[t].success[j].count;
        };
        require(count(a) + losses == count(b) + wins,
                "Stride effects do not sum");
      }
    }
  }
};
} // namespace chains
