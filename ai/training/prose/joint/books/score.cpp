// Apply exactly the same scoring to books or articles. Keep full page counts
// in memory so every book's weight and every leave-one-out effect can be read.
#include "../gap/score.hpp"
#include <cmath>
#include <iomanip>
#include <iostream>

namespace {
using namespace prose;
using gap_scoring::Adjustments;
using Name = std::string_view;
using Real = long double;

enum Scope { all, clear, letters, unseen, spaced, unknown, first, scopes };
constexpr std::array groups{"all",    "clear",   "letters", "unseen",
                            "spaced", "unknown", "first"};
struct Count {
  Id n = 0, changed = 0, before = 0, after = 0, gain = 0, loss = 0;
  void add(bool different, bool old, bool now) {
    ++n;
    changed += different;
    before += old;
    after += now;
    gain += now && !old;
    loss += old && !now;
  }
  void plus(Count c) {
    n += c.n;
    changed += c.changed;
    before += c.before;
    after += c.after;
    gain += c.gain;
    loss += c.loss;
  }
  int net() const { return int(gain) - int(loss); }
  Real pp() const { return n ? Real(100) * net() / n : 0; }
  void write(std::ostream &out) const {
    require(before + gain == after + loss && gain + loss <= changed &&
                changed <= n,
            "Invalid counts");
    out << '\t' << n << '\t' << changed << '\t' << before << '\t' << after
        << '\t' << gain << '\t' << loss;
  }
};
struct Work {
  Id page;
  Count value;
};

struct Measure {
  std::vector<Work> counts;
  void add(Id page, bool diff, bool old, bool now) {
    if (counts.empty() || counts.back().page != page)
      counts.push_back({page, {}});
    counts.back().value.add(diff, old, now);
  }
  void print(std::ostream &out, std::ostream &details, bool books, Name method,
             Name baseline, Name scope, Id h) const {
    if (counts.empty())
      return;
    auto labels = [&](std::ostream &s) {
      s << h << '\t' << baseline << '\t' << method << '\t' << scope;
    };
    Count totals{};
    Id up = 0, down = 0;
    Real sum = 0;
    std::array<Work, 3> top{};
    for (auto [page, c] : counts) {
      if (books) {
        labels(details);
        details << '\t' << page;
        c.write(details);
        details << '\n';
      }
      sum += c.pp();
      up += c.net() > 0;
      down += c.net() < 0;
      totals.plus(c);
      // Earlier pages retain priority on equal positive contributions.
      Work candidate{page, c};
      for (auto &best : top)
        if (candidate.value.net() > best.value.net() ||
            (candidate.value.net() > 0 &&
             candidate.value.net() == best.value.net() &&
             candidate.page < best.page))
          std::swap(candidate, best);
    }
    Real mean = sum / counts.size(), squared = 0;
    Real low = 101, high = -101;
    for (auto [page, c] : counts) {
      squared += (c.pp() - mean) * (c.pp() - mean);
      if (totals.n != c.n) {
        Real fraction = 100 * Real(totals.net() - c.net()) / (totals.n - c.n);
        low = std::min(low, fraction);
        high = std::max(high, fraction);
      }
    }
    Count dropped{};
    for (auto w : top)
      dropped.plus(w.value);
    labels(out);
    out << '\t' << counts.size();
    totals.write(out);
    out << '\t' << up << '\t' << down << '\t' << totals.pp() << '\t' << mean;
    if (counts.size() > 1)
      out << '\t' << std::sqrt(squared / (counts.size() - 1)) << '\t' << low
          << '\t' << high;
    else
      out << "\tNA\tNA\tNA";
    out << '\t' << dropped.n << '\t' << dropped.net() << '\t';
    if (totals.n > dropped.n)
      out << 100 * Real(totals.net() - dropped.net()) / (totals.n - dropped.n);
    else
      out << "NA";
    out << '\n';
  }
};
struct Position {
  Id page;
  bool eligible, is_clear, alphabetic, fresh, space, rare;
  Reply truth;
};

struct Book {
  std::array<Measure, scopes> scores;
  Id earliest = missing;
  void add(const Position &p, Reply baseline, Reply trial, bool whole) {
    auto same = [&](Reply a, Reply b) { return whole ? a == b : a[0] == b[0]; };
    bool change = !same(baseline, trial);
    bool initial = change && p.page != earliest;
    if (initial)
      earliest = p.page;
    if (!p.eligible)
      return;
    bool before = same(p.truth, baseline), after = same(p.truth, trial);
    auto add = [&](Scope scope) {
      scores[scope].add(p.page, change, before, after);
    };
    add(all);
    if (p.is_clear)
      add(clear);
    if (p.alphabetic)
      add(letters);
    if (p.fresh)
      add(unseen);
    if (whole && p.space)
      add(spaced);
    if (p.rare)
      add(unknown);
    if (initial)
      add(first);
  }
};

struct Writer {
  static constexpr std::array labels{
      "three",    "primary", "original_gap", "rare", "gap",
      "combined", "strong",  "rare",         "gap",  "combined"};
  bool whole, strong;
  Adjustments high, earlier, free, rare, gap, both;
  std::array<Book, labels.size()> panel;
  Writer(Source s, const Path &work, const Path &other, const Path &blank,
         bool h, bool use)
      : whole(h), strong(use),
        high(use ? s.table("literal", h ? "strong_six" : "strong_next")
                 : blank),
        earlier(h ? blank : work / (s.split + ".primary")),
        free(other / (h ? "main.whole" : "firm.column")),
        rare(work / (s.split + (h ? ".rare_six" : ".rare_next"))),
        gap(work / (s.split + (h ? ".gap_six" : ".gap_next"))),
        both(work / (s.split + (h ? ".six" : ".next"))) {}
  void observe(const Position &p, Id i, Reply one, Reply three) {
    auto enhanced = high.reuse(i, one);
    panel[0].add(p, one, three, whole);
    if (!whole)
      panel[1].add(p, one, earlier.reuse(i, one), whole);
    panel[2].add(p, one, free.reuse(i, one), whole);
    if (strong)
      panel[6].add(p, one, enhanced, whole);
    auto measure = [&](Id j, Adjustments &ledger) {
      auto prior = ledger.at;
      auto candidate = ledger.reuse(i, one);
      panel[j].add(p, one, candidate, whole);
      if (strong)
        panel[j + 4].add(p, enhanced, prior != ledger.at ? candidate : enhanced,
                         whole);
    };
    measure(3, rare);
    measure(4, gap);
    measure(5, both);
  }
  void finish(std::ostream &out, std::ostream &per, bool books) {
    for (auto ledger : {&high, &earlier, &free, &rare, &gap, &both})
      ledger->done();
    for (Id j = 0; j < panel.size(); ++j)
      for (Id k = 0; k < scopes; ++k)
        panel[j].scores[k].print(out, per, books, labels[j],
                                 j >= 7 ? "strong" : "one", groups[k],
                                 whole ? 6 : 1);
  }
};

void run(Source s, const Path &work, const Path &other, const Path &out,
         bool strong, bool books) {
  Text target(s.target());
  File<Id> train(s.index() / "text"), pages(s.target() / "pages"),
      overlap(s.table("overlap", "rows")), seen(s.table("overlap", "six"));
  File<uint8_t> alpha(s.target() / "letters");
  File<Literal> one(s.table("literal", "one")),
      three(s.table("literal", "three"));
  require(target.tokens() == one.size() && one.size() == three.size() &&
              seen.size() == one.size() && target.rows() == pages.size() &&
              overlap.size() == pages.size() * 2,
          "Inconsistent sizes");
  Writer next(s, work, other, out / "empty", false, strong),
      six(s, work, other, out / "empty", true, strong);
  for (Id row = 0; row < target.rows(); ++row) {
    bool nice = !overlap[row * 2] && !overlap[row * 2 + 1];
    auto data = target.row(row);
    for (Id cut = 1; cut <= data.size(); ++cut) {
      Id pos = target.starts[row] + cut - 1, i = pos - row - 2;
      Reply truth = after(target.words.view(), pos);
      Position point{pages[row],    true,
                     nice,          bool(alpha[truth.front()]),
                     !seen[i],      (cut - 1) % 6 == 0,
                     !one[i].width, truth};
      next.observe(point, i, one[i].answer(train.view(), true),
                   three[i].answer(train.view(), true));
      point.eligible = truth.back() != 0;
      point.alphabetic =
          point.eligible &&
          std::ranges::all_of(truth, [&](Id x) { return bool(alpha[x]); });
      six.observe(point, i, one[i].answer(train.view(), false),
                  three[i].answer(train.view(), false));
    }
  }
  std::ofstream summary(out / "summary.tsv"), per(out / "by_work.tsv");
  for (auto f : {&summary, &per}) {
    f->exceptions(std::ios::badbit | std::ios::failbit);
    *f << std::fixed << std::setprecision(7)
       << "horizon\tbaseline\tmethod\tgroup\t"
       << (f == &summary ? "works" : "work")
       << "\tn\tchanged\tbefore\tafter\tgain\tloss";
  }
  summary << "\tup\tdown\tpp\tmean_pp\tsd_pp\tlow_pp\thigh_pp\tdropped_"
             "n\tdropped_net\trest_pp\n";
  per << '\n';
  next.finish(summary, per, books);
  six.finish(summary, per, books);
  summary.close();
  per.close();
}
} // namespace

int main(int argc, char **argv) try {
  prose::require(argc == 8,
                 "Expected base split ledgers gaps output strong books");
  run({argv[1], argv[2]}, argv[3], argv[4], argv[5], std::stoi(argv[6]),
      std::stoi(argv[7]));
} catch (std::exception &err) {
  std::cerr << err.what() << '\n';
  return 1;
}
