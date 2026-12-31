// Keep paired changes and their page totals. A page can contribute
// many related cuts. The integer sums also permit a page-clustered
// standard error of a difference in proportions.
#pragma once
#include "ledger.hpp"
#include <ostream>

namespace revision {
using Signed = int64_t;
struct PairCount {
  Id different = 0, wins = 0, losses = 0;
  Id pages = 0, up = 0, down = 0;
  Id current = missing;
  Signed total = 0, margin = 0, nn = 0, mm = 0, mn = 0, high = 0, low = 0;

  void end_page() {
    if (!total)
      return;
    ++pages;
    up += margin > 0;
    down += margin < 0;
    nn += total * total;
    mm += margin * margin;
    mn += margin * total;
    high = std::max(high, margin);
    low = std::min(low, margin);
    margin = total = 0;
  }
  void add(Id page, bool a, bool b, bool diff) {
    if (page != current) {
      end_page();
      current = page;
    }
    ++total;
    margin += Signed(a) - Signed(b);
    different += diff;
    wins += a && !b;
    losses += b && !a;
  }
  void print(std::ostream &out) {
    end_page();
    out << '\t' << different << '\t' << wins << '\t' << losses << '\t' << pages
        << '\t' << up << '\t' << down << '\t' << high << '\t' << low << '\t'
        << nn << '\t' << mm << '\t' << mn;
  }
};

struct Hit {
  bool issued, first, two, three, six, full;
};
inline Hit match(const Reply &reply, const Reply &author) {
  bool one = reply[0] == author[0];
  bool two = one && author[1] && reply[1] == author[1];
  bool three = two && author[2] && reply[2] == author[2];
  bool full = reply == author;
  return {reply[0] != missing,         one, two, three,
          full && bool(author.back()), full};
}

struct Totals {
  Id issued = 0, first = 0, two = 0, three = 0, six = 0, full = 0;
  void add(Hit h) {
    issued += h.issued;
    first += h.first;
    two += h.two;
    three += h.three;
    six += h.six;
    full += h.full;
  }
  void print(std::ostream &out) const {
    out << '\t' << issued << '\t' << first << '\t' << two << '\t' << three
        << '\t' << six << '\t' << full;
  }
};

struct Occasions {
  Id row = missing, pages = 0, n = 0, n2 = 0, n3 = 0, n6 = 0;
  void observe(Id page, const Reply &truth) {
    if (page != row) {
      row = page;
      ++pages;
    }
    ++n;
    n2 += truth[1] != 0;
    n3 += truth[2] != 0;
    n6 += truth.back() != 0;
  }
  void print(std::ostream &out) const {
    out << '\t' << pages << '\t' << n << '\t' << n2 << '\t' << n3 << '\t' << n6;
  }
};

struct Contest {
  Rule a, b;
};
constexpr auto comparisons =
    std::to_array<Contest>({{marked, base},
                            {marked_col, base_col},
                            {marked, bridge},
                            {marked, older},
                            {marked, same_width},
                            {marked, supported},
                            {marked, rotated},
                            {marked, raw},
                            {marked, late},
                            {marked, donor},
                            {marked, zero},
                            {marked, equal_width},
                            {marked, displaced},
                            {marked, immediate},
                            {marked, guarded},
                            {pair_hold, base},
                            {pair_hold, pair_mirror},
                            {pair_hold, pair_width},
                            {signed_slots, unsigned_slots},
                            {previous, base},
                            {isolated, base_col},
                            {restored, marked},
                            {restored_col, marked_col},
                            {combined, base},
                            {combined_col, base_col},
                            {combined, marked},
                            {combined_col, marked_col},
                            {repeat, base},
                            {both, base},
                            {repeat, wrong_y},
                            {repeat, wrong_at},
                            {bridge, base},
                            {near, early},
                            {near, recent}});

struct Test {
  Set responses{};
  std::array<Hit, rules> scores{};
  Reply truth;
  Id page;
  Test(const Issued &book, Id n, const Reply &answer, Id row)
      : truth(answer), page(row) {
    for (Id j = 0; j < rules; ++j) {
      responses[j] = book.reply(n, j);
      scores[j] = match(responses[j], answer);
    }
  }
};
struct Stratum {
  Occasions opportunities;
  std::array<Totals, rules> totals{};
  std::array<PairCount, comparisons.size()> one{}, six{};
  void add(const Test &t) {
    opportunities.observe(t.page, t.truth);
    for (Id j = 0; j < rules; ++j)
      totals[j].add(t.scores[j]);
    for (Id j = 0; j < comparisons.size(); ++j) {
      auto [a, b] = comparisons[j];
      one[j].add(t.page, t.scores[a].first, t.scores[b].first,
                 t.responses[a].front() != t.responses[b].front());
      if (t.truth.back())
        six[j].add(t.page, t.scores[a].six, t.scores[b].six,
                   t.responses[a] != t.responses[b]);
    }
  }
  void print(std::string_view key, std::ostream &table, std::ostream &pairs) {
    for (Id j = 0; j < rules; ++j) {
      table << key << '\t' << names[j];
      opportunities.print(table);
      totals[j].print(table);
      table << '\n';
    }
    for (Id j = 0; j < comparisons.size(); ++j) {
      auto [a, b] = comparisons[j];
      pairs << key << '\t' << names[a] << '\t' << names[b] << '\t'
            << opportunities.n << '\t' << opportunities.n6;
      one[j].print(pairs);
      six[j].print(pairs);
      pairs << '\n';
    }
  }
};
inline void headings(std::ostream &table, std::ostream &pairs) {
  table << "group\trule\tpages\tn\tn2\tn3\tn6\tissued\tfirst\ttwo\tthree\tsix\t"
           "full\n";
  pairs << "group\ta\tb\tn\tn6";
  for (auto suffix : {"1", "6"})
    for (auto key : {"diff", "wins", "losses", "pages", "up", "down", "high",
                     "low", "nn", "mm", "mn"})
      pairs << '\t' << key << suffix;
  pairs << '\n';
}
} // namespace revision
