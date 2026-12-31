// Every comparison has the same opportunities on its two sides.
// Cluster changes by article because neighboring requests overlap heavily.
#pragma once
#include "history.hpp"
#include <cmath>
#include <iomanip>

namespace history {
struct Target {
  Id page, remaining;
  Tail gold;
  bool training, earlier, same, words;
  bool six() const { return remaining >= horizon; }
  bool novel() const { return !training && !earlier && !same; }
};

Id agreement(const Tail &a, const Tail &b) {
  for (Id i = 0; i < horizon; ++i)
    if (a[i] != b[i])
      return i;
  return horizon;
}
struct Result {
  Tail answer;
  Id equal;
  Result(Tail a, const Target &t) : answer(a), equal(agreement(a, t.gold)) {}
  bool offered() const { return answer[0] != missing; }
};

struct Pages {
  Id last = missing, n = 0, count = 0, up = 0, down = 0;
  int net = 0;
  double sum = 0, squares = 0;
  std::array<int, 10> best{};
  void finish() {
    if (!n)
      return;
    ++count;
    up += net > 0;
    down += net < 0;
    double value = 100.0 * net / n;
    sum += value;
    squares += value * value;
    if (net > best[0]) {
      best[0] = net;
      std::sort(best.begin(), best.end());
    }
    n = 0;
    net = 0;
  }
  void add(Id page, int d) {
    if (last != page) {
      finish();
      last = page;
    }
    ++n;
    net += d;
  }
  void print(std::ostream &out) {
    finish();
    double mean = sum / count;
    double variance = std::max(0., squares / count - mean * mean);
    Id top = 0;
    for (int d : best)
      top += d;
    out << '\t' << count << '\t' << up << '\t' << down << '\t' << mean << '\t';
    if (count < 2)
      out << "NA";
    else
      out << std::sqrt(variance / (count - 1));
    out << '\t' << top;
  }
};

struct Counter {
  Wide n = 0, active = 0, written = 0, changes = 0, old = 0, hits = 0, wins = 0,
       losses = 0;
  Pages pages;
  void add(Id page, Id need, const Result &a, const Result &b, Id common,
           bool used) {
    ++n;
    active += used;
    written += b.offered();
    changes += common < need;
    bool before = a.equal >= need;
    bool after = b.equal >= need;
    old += before;
    hits += after;
    wins += after && !before;
    losses += before && !after;
    pages.add(page, after - before);
  }
};

enum Measure {
  NextMass,
  FirstReal,
  Two,
  Three,
  Six,
  Words,
  Untrained,
  Unseen,
  Short,
  Ending,
  Through,
  Count
};
constexpr std::array<const char *, Count> metrics{
    "next",      "real",   "two",   "three",  "six",    "words",
    "untrained", "unseen", "short", "ending", "through"};

struct Pair {
  std::array<Counter, Count> amounts;
  void add(const Target &t, const Result &a, const Result &b, bool used = true,
           bool first_only = false) {
    Id common = agreement(a.answer, b.answer);
    auto see = [&](Measure m, Id need) {
      amounts[m].add(t.page, need, a, b, common, used);
    };
    see(NextMass, 1);
    if (t.remaining)
      see(FirstReal, 1);
    else
      see(Ending, 1);
    if (first_only)
      return;
    if (t.remaining >= 2)
      see(Two, 2);
    if (t.remaining >= 3)
      see(Three, 3);
    if (t.six()) {
      see(Six, 6);
      if (t.words)
        see(Words, 6);
      if (!t.training)
        see(Untrained, 6);
      if (t.novel())
        see(Unseen, 6);
    } else {
      see(Short, 6);
    }
    see(Through, 6);
  }
  static void header(std::ostream &out) {
    out << "comparison\tmetric\tcuts\tactive\twritten\tchanges\tbase\thits"
           "\tgains\tlosses\tpages\tup\tdown\tmean_pp\tse_pp\ttop10\n";
  }
  void print(std::ostream &out, std::string name) {
    for (Id i = 0; i < Count; ++i) {
      auto &x = amounts[i];
      if (!x.n)
        continue;
      require(x.old + x.wins == x.hits + x.losses && x.changes <= x.active &&
                  x.hits <= x.written && x.wins + x.losses <= x.changes,
              "Invalid paired counts");
      out << name << '\t' << metrics[i] << '\t' << x.n << '\t' << x.active
          << '\t' << x.written << '\t' << x.changes << '\t' << x.old << '\t'
          << x.hits << '\t' << x.wins << '\t' << x.losses;
      x.pages.print(out);
      out << '\n';
    }
  }
};

// Register comparisons once at startup. Neither labels nor page ordinals
// affect any proposal.
struct Report {
  std::vector<std::pair<std::string, Pair>> rows;
  Id insert(std::string label) {
    rows.emplace_back(std::move(label), Pair{});
    return rows.size() - 1;
  }
  Pair &operator[](Id i) { return rows[i].second; }
  void save(Path file) {
    std::ofstream out(file);
    out.exceptions(std::ios::badbit | std::ios::failbit);
    out << std::fixed << std::setprecision(8);
    Pair::header(out);
    for (auto &[name, row] : rows)
      row.print(out, name);
    out.close();
  }
};
} // namespace history
