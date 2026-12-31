#pragma once
#include "exposure.hpp"
#include <map>
namespace chains {
constexpr std::array targets{1u, 2u, 3u, 6u, 12u, 18u, 24u, 36u, 60u, farthest};
using SourceCounts = std::array<Id, pools.size()>;
using Kinds = std::array<Id, kinds.size()>;
constexpr Id writers = modes;

inline std::ofstream dest(const Path &folder, std::string name) {
  std::ofstream output(folder / (name + ".tsv"));
  output.exceptions(std::ios::failbit | std::ios::badbit);
  return output;
}

struct Common {
  Id count = 0, clear = 0, first = 0, spaced = 0, initial = 0, unseen = 0;
  Kinds groups{};
  SourceCounts pools{};
  Properties features;
  void add(const Observation &o, Id source, bool initial_page, bool spacing,
           Id spelling, Id band) {
    ++count;
    clear += o.clear;
    initial += o.initial;
    unseen += o.unseen;
    first += initial_page;
    spaced += spacing;
    ++groups[o.kind];
    ++pools[source];
    features.record(spelling, !source);
    features.mix[band].record(o.clear, !source);
  }
  void list(std::ostream &output) const {
    for (auto n : {count, clear, first, spaced, initial, unseen})
      output << '\t' << n;
  }
};

struct Hit : Common {
  Id last = missing, articles = 0, net_rows = 0, limit = 0;
  Id ended = 0, absent_clear = 0, absent_last = missing, absent_articles = 0;
  Id unique = 0, disjoint = 0, last_absent = 0;
  Id last_link = 0, any_pair = 0, any_six = 0, any_block = 0;
  void hit(const Observation &o, Id end, Id source, bool first, bool spacing,
           bool stop, Id spelling, Id band) {
    add(o, source, first, spacing, spelling, band);
    ended += stop;
    if (last != o.page) {
      ++articles;
      last = o.page;
    }
    // Greedily take the earliest finishing hit within this paragraph.
    if (o.number >= limit) {
      ++net_rows;
      limit = end;
    }
    if (source)
      return;
    absent_clear += o.clear;
    if (o.number >= last_absent) {
      ++disjoint;
      last_absent = end;
    }
    if (absent_last != o.page) {
      ++absent_articles;
      absent_last = o.page;
    }
    Id h = end - o.number;
    if (h >= 12) {
      any_pair += o.gaps.pair <= h;
      any_six += o.gaps.six <= h;
      any_block += o.gaps.block <= h;
      last_link += o.gaps.boundary;
    }
  }
};

struct Trials {
  Common real;
  Id last_page = missing, absent = 0;
  std::array<Hit, writers> success{};
  // Spans point into the read-only reference throughout scoring. Compare the
  // entire content so that spelling equality never depends on a checksum.
  struct Order {
    bool operator()(Span x, Span y) const {
      return std::lexicographical_compare(x.begin(), x.end(), y.begin(),
                                          y.end());
    }
  };
  std::map<Span, Id, Order> seen;
  void consider(const Observation &o, const Runs &r, Id total, Id h,
                Span future) {
    auto key = o.source.at(h);
    bool first = o.page != last_page, spacing = o.cut % h == o.row % h;
    Id spelling = o.spelling.mask(o.cut + h);
    Id letters = o.letters[0] - o.letters[h];
    Id band =
        (2 * letters >= h) + (5 * letters >= 4 * h) + (10 * letters >= 9 * h);
    real.add(o, key, first, spacing, spelling, band);
    last_page = o.page;
    absent += !key && o.clear;
    Id mask = 0;
    for (Id j = 0; j < total; ++j) {
      if (r[j].real < h)
        continue;
      success[j].hit(o, o.number + h, key, first, spacing, r[j].reason == exact,
                     spelling, band);
      mask |= 1u << j;
    }
    if (mask && !key && h >= 12) {
      auto &bits = seen[future.first(h)];
      Id fresh = mask & ~bits;
      bits |= mask;
      for (; fresh; fresh &= fresh - 1)
        ++success[std::countr_zero(fresh)].unique;
    }
  }
};

struct Longest {
  Id length = 0, number = missing, page = missing, row = missing, cut = missing;
  void consider(const Observation &o, Id best) {
    if (best > length) {
      length = best;
      number = o.number;
      page = o.page;
      row = o.row;
      cut = o.cut;
    }
  }
};
struct Record {
  std::array<std::array<Id, reasons>, targets.size() + 1> stops{};
  Id through = 0;
  uint64_t matched = 0;
  Longest longest, clear, absent, clear_absent, stop, absent_stop;
  void add(const Observation &o, const Run &r, Id bucket) {
    ++stops[bucket][r.reason];
    through += r.reason == exact;
    matched += r.real;
    longest.consider(o, r.real);
    if (o.clear)
      clear.consider(o, r.real);
    if (r.reason == exact)
      stop.consider(o, r.real);
    if (r.real > o.source.length()) {
      absent.consider(o, r.real);
      if (o.clear)
        clear_absent.consider(o, r.real);
      if (r.reason == exact)
        absent_stop.consider(o, r.real);
    }
  }
  void show(std::ostream &out, std::ostream &ending, Id j) const {
    auto name = title(j);
    auto write = [&](const std::string &screen, const Longest &where) {
      out << name << '\t' << screen << '\t' << where.length;
      if (where.number != missing)
        out << '\t' << where.number << '\t' << where.page << '\t' << where.row
            << '\t' << where.cut + 1;
      else
        out << "\t-\t-\t-\t-";
      out << '\n';
    };
    write("any", longest);
    write("clear", clear);
    write("absent", absent);
    write("clear_absent", clear_absent);
    write("to_end", stop);
    write("absent_to_end", absent_stop);
    for (Id i = 0; i < stops.size(); ++i) {
      auto &n = stops[i];
      ending << name << '\t' << (i ? targets[i - 1] : 0) << '\t';
      if (i < targets.size())
        ending << targets[i] - 1;
      else
        ending << "max";
      Id all = 0;
      for (auto x : n)
        all += x;
      ending << '\t' << all;
      for (auto x : n)
        ending << '\t' << x;
      ending << '\n';
    }
  }
};

struct Summary {
  std::array<Trials, targets.size()> groups;
  std::array<Record, modes> results;
  Id total, cuts = 0;
  explicit Summary(Id total) : total(total) {}
  void take(const Observation &o, const Runs &answers, Span future) {
    ++cuts;
    Id i = 0;
    for (; i < targets.size() && targets[i] <= o.remaining; ++i)
      groups[i].consider(o, answers, total, targets[i], future);
    for (Id j = 0; j < total; ++j)
      results[j].add(o, answers[j], i);
  }
  void publish(Path out) {
    auto scores = dest(out, "runs"), seen = dest(out, "exposure"),
         fresh = dest(out, "absence"), ends = dest(out, "ends"),
         longest = dest(out, "longest"), word = dest(out, "first"),
         vocabulary = dest(out, "words"), density = dest(out, "density");
    scores << "writer\th\tcuts\tthrough\tcomplete\tmatched\tavailable\tclear\tf"
              "irst\tspaced\tinitial\tunseen"
              "\thits\tclear_hits\tfirst_hits\tspaced_hits\tinitial_"
              "hits\tunseen_hits"
              "\tarticles\tdisjoint\tcomplete_long\n";
    seen << "writer\th\tpool\tavailable\thits\n";
    fresh << "writer\th\tavailable\thits\tclear\tclear_"
             "hits\tarticles\tdisjoint\tdistinct"
             "\tnew_block\tnew_six\tnew_pair\tnew_join\n";
    ends << "writer\tfrom\tthrough\tcuts\twrong\tearly_end\tmiss_"
            "end\tabstain\tcorrect_end\n";
    longest << "writer\tscope\treal\trequest\tarticle\trow\tvisible\n";
    word << "writer\th\tkind\tavailable\thits\n";
    vocabulary << "writer\th\tfeature\tavailable\thits\tabsent\tabsent_hits\n";
    density << "writer\th\tminimum_pct\tavailable\thits\tclear\tclear_"
               "hits\tabsent\tabsent_hits\tboth\tboth_hits\n";
    for (Id j = 0; j < total; ++j) {
      auto &x = results[j];
      auto name = title(j);
      x.show(longest, ends, j);
      for (Id t = 0; t < targets.size(); ++t) {
        Id h = targets[t];
        auto &g = groups[t];
        auto &v = g.success[j];
        require(v.ended <= x.through && v.count <= g.real.count &&
                    v.count >= v.ended,
                "Inconsistent totals");
        scores << name << '\t' << h << '\t' << cuts << '\t'
               << v.count + x.through - v.ended << '\t' << x.through << '\t'
               << x.matched;
        g.real.list(scores);
        v.list(scores);
        scores << '\t' << v.articles << '\t' << v.net_rows << '\t' << v.ended
               << '\n';
        for (Id k = 0; k < pools.size(); ++k)
          seen << name << '\t' << h << '\t' << pools[k] << '\t'
               << g.real.pools[k] << '\t' << v.pools[k] << '\n';
        for (Id k = 0; k < kinds.size(); ++k)
          word << name << '\t' << h << '\t' << kinds[k] << '\t'
               << g.real.groups[k] << '\t' << v.groups[k] << '\n';
        for (Id k = 0; k < flags.size(); ++k)
          vocabulary << name << '\t' << h << '\t' << flags[k] << '\t'
                     << g.real.features.all[k] << '\t' << v.features.all[k]
                     << '\t' << g.real.features.absent[k] << '\t'
                     << v.features.absent[k] << '\n';
        require(v.features.all.back() == 0,
                "A writer introduced an unavailable spelling");
        for (Id k = 0; k < bands.size(); ++k) {
          auto &denom = g.real.features.mix[k], &num = v.features.mix[k];
          density << name << '\t' << h << '\t' << bands[k];
          for (auto part :
               {&Band::count, &Band::clear, &Band::absent, &Band::both})
            density << '\t' << denom.*part << '\t' << num.*part;
          density << '\n';
        }
        if (h < 12)
          continue;
        fresh << name << '\t' << h;
        for (auto value :
             {g.real.pools[0], v.pools[0], g.absent, v.absent_clear,
              v.absent_articles, v.disjoint, v.unique, v.any_block, v.any_six,
              v.any_pair, v.last_link})
          fresh << '\t' << value;
        fresh << '\n';
      }
    }
  }
};
} // namespace chains
