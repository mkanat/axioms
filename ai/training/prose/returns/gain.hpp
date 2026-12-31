// Shared page and interval comparisons for the two follow-up studies.
#pragma once
#include "vote.hpp"
#include <iostream>
#include <map>
#include <set>
#include <string_view>
namespace gain {
using namespace returns;
using Label = std::string_view;
using Change = std::map<Id, int>;
struct Context {
  Id page, pos, remaining;
  Reply truth, before, retained, literal;
};
struct Group {
  Id n = 0, n6 = 0, diff = 0, diff6 = 0, old6 = 0, new6 = 0, lit6 = 0;
  Id win1 = 0, lose1 = 0, win6 = 0, lose6 = 0, win = 0, lose = 0;
  Id prev = missing, pages = 0;
  Change effect;
  void add(const Context &c, const Reply &result) {
    ++n;
    if (prev != c.page) {
      ++pages;
      prev = c.page;
    }
    auto &a = c.before;
    bool changed = a != result;
    bool former = a == c.truth, now = result == c.truth;
    diff += changed;
    if (changed) {
      win1 += (a[0] != c.truth[0] && result[0] == c.truth[0]);
      lose1 += (a[0] == c.truth[0] && result[0] != c.truth[0]);
      win += now;
      lose += former;
    }
    if (c.remaining < 6)
      return;
    ++n6;
    old6 += former;
    new6 += now;
    lit6 += c.literal == c.truth;
    diff6 += changed;
    if (changed) {
      win6 += now;
      lose6 += former;
      effect[c.page] += int(now) - int(former);
    }
  }

  void show(Label label) const {
    int up = 0, down = 0, total = 0;
    std::vector<int> positive;
    for (auto [_, d] : effect) {
      total += d;
      up += d > 0;
      down += d < 0;
      if (d > 0)
        positive.push_back(d);
    }
    std::ranges::sort(positive, std::greater{});
    require(int(old6) + total == int(new6) && int(win6) - int(lose6) == total,
            "Inconsistent paired comparison");
    int first = total, ten = total;
    for (Id i = 0; i < 10 && i < positive.size(); ++i) {
      ten -= positive[i];
      if (!i)
        first = ten;
    }
    std::cout << label;
    for (Id x : {n, pages, n6, diff, diff6, lit6, old6, new6, win1, lose1, win6,
                 lose6, win, lose})
      std::cout << '\t' << x;
    for (int x : {up, down, total, first, ten})
      std::cout << '\t' << x;
    std::cout << '\n';
  }
};

inline void header() {
  std::cout << "group\tn\tpages\tn6\tdiff\tdiff6\tliteral6\told6\tnew6\twin1"
               "\tlose1\twin6\tlose6\twin_full\tlose_"
               "full\tup\tdown\tnet6\texcept_best\texcept_ten\n";
}
} // namespace gain
