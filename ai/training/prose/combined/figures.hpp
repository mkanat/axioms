#pragma once
#include "rule.hpp"
#include <iostream>
#include <string_view>
#include <vector>

namespace combined {
using Label = std::string_view;

struct Hit {
  Id equal = 0;
  Hit() = default;
  // Once earlier End matches, both replies have canonical zero padding,
  // so the full six positions of storage must agree.
  Hit(const Reply &wanted, const Reply &r)
      : equal(std::mismatch(wanted.begin(), wanted.end(), r.begin()).first -
              wanted.begin()) {}
  int next() const { return equal > 0; }
  int full() const { return equal == horizon; }
};

struct Changes {
  int net = 0;
  Id up = 0, down = 0;
  std::vector<Id> positives;
  void close() {
    up += net > 0;
    down += net < 0;
    if (net > 0)
      positives.push_back(net);
    net = 0;
  }
  void write(int difference) {
    close();
    int without = difference;
    std::ranges::sort(positives, std::greater{});
    for (Id i = 0; i < positives.size() && i < 10; ++i)
      without -= positives[i];
    std::cout << '\t' << up << '\t' << down << '\t' << without;
  }
};

struct Panel {
  Id pages = 0, prior = missing, n = 0, n2 = 0, n3 = 0, n6 = 0, changes = 0,
     first = 0;
  Id prev1 = 0, prev2 = 0, prev3 = 0, prev6 = 0, prev_full = 0, win1 = 0,
     lose1 = 0, win6 = 0, lose6 = 0, win = 0, lose = 0;
  Id stop = 0, stop_correct = 0, old_stop = 0, old_stop_correct = 0, pass = 0,
     agreed = 0;
  Id got2 = 0, got3 = 0;
  Changes next, six, full;
  void add(Id page, Id remaining, const Table &t,
           const std::array<Hit, options> &h, Id from, Id to) {
    if (page != prior) {
      next.close();
      six.close();
      full.close();
      prior = page;
      ++pages;
    }
    auto &a = t.reply[from], &b = t.reply[to];
    auto x = h[from], y = h[to];
    ++n;
    bool enough = remaining >= 6;
    n2 += remaining >= 2;
    n3 += remaining >= 3;
    n6 += enough;
    prev1 += x.next();
    prev2 += remaining >= 2 && x.equal >= 2;
    prev3 += remaining >= 3 && x.equal >= 3;
    got2 += remaining >= 2 && y.equal >= 2;
    got3 += remaining >= 3 && y.equal >= 3;
    prev6 += enough && x.full();
    prev_full += x.full();
    stop += b[0] == 0;
    stop_correct += b[0] == 0 && y.next();
    old_stop += a[0] == 0;
    old_stop_correct += a[0] == 0 && x.next();
    pass += b[0] == missing;
    agreed += x.full() && y.full();
    if (a == b)
      return;
    ++changes;
    if (a[0] != b[0]) {
      ++first;
      win1 += y.next();
      lose1 += x.next();
      next.net += y.next() - x.next();
    }
    win += y.full();
    lose += x.full();
    full.net += y.full() - x.full();
    if (enough) {
      win6 += y.full();
      lose6 += x.full();
      six.net += y.full() - x.full();
    }
  }
  static void header() {
    std::cout << "trial\tcomparison\tslice\tpages\tn\tn2\tn3\tn6\tdiff\tdiff1\t"
                 "pass\told_end\told_end_hit\tend\tend_hit"
                 "\tbase1\ttrial1\twin1\tlose1\tbase2\ttrial2\tbase3\ttrial3\tb"
                 "ase6\ttrial6\twin6\tlose6"
                 "\tbase_full\ttrial_full\twin_full\tlose_full"
                 "\tup1\tdown1\twithout_ten1\tup6\tdown6\twithout_ten6\tup_"
                 "full\tdown_full\twithout_ten_full\n";
  }
  void show(Label name, Label reference, Label slice) {
    if (!n)
      return;
    require(agreed + lose == prev_full, "Inconsistent match");
    std::cout << name << '\t' << reference << '\t' << slice;
    for (auto v : {pages,     n,
                   n2,        n3,
                   n6,        changes,
                   first,     pass,
                   old_stop,  old_stop_correct,
                   stop,      stop_correct,
                   prev1,     prev1 + win1 - lose1,
                   win1,      lose1,
                   prev2,     got2,
                   prev3,     got3,
                   prev6,     prev6 + win6 - lose6,
                   win6,      lose6,
                   prev_full, prev_full + win - lose,
                   win,       lose})
      std::cout << '\t' << v;
    next.write(int(win1) - int(lose1));
    six.write(int(win6) - int(lose6));
    full.write(int(win) - int(lose));
    std::cout << '\n';
  }
};
} // namespace combined
