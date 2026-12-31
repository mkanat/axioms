// Scores are formed only after each proposal and its evidence have been stored.
#pragma once
#include "reopen.hpp"
#include <iostream>
#include <map>

namespace shorter {
struct Situation {
  const Pair &d;
  Span training, row;
  Id page, cut;
  Reply one, proposed, truth;
  bool clear, novel, earlier, unknown;
  Id remaining() const { return row.size() - cut; }
  Span x() const { return row.subspan(d.x, d.w); }
  Span y() const { return training.subspan(d.y, d.v); }
  Reply donor() const { return after(training, d.p); }
  bool at(Span words, Id distance) const {
    return cut + distance + words.size() <= row.size() &&
           std::ranges::equal(words, row.subspan(cut + distance, words.size()));
  }
};
struct Tab {
  Id n = 0, n6 = 0, changed = 0, changed6 = 0, first = 0, last = missing,
     pages = 0;
  Id win1 = 0, loss1 = 0, win6 = 0, loss6 = 0, win = 0, loss = 0, right6 = 0;
  Id positive = 0, negative = 0, slot = 0, stay = 0, both = 0, displaced = 0,
     correct_lead = 0;
  int net = 0;
  void close() {
    positive += net > 0;
    negative += net < 0;
    net = 0;
  }
  void add(const Situation &s, const Reply &a, const Reply &b) {
    if (last != s.page) {
      close();
      last = s.page;
      ++pages;
    }
    ++n;
    bool good = b == s.truth, before = a == s.truth;
    bool six = s.remaining() >= horizon;
    n6 += six;
    right6 += six && good;
    if (a != b) {
      ++changed;
      first += a[0] != b[0];
      win1 += a[0] != s.truth[0] && b[0] == s.truth[0];
      loss1 += a[0] == s.truth[0] && b[0] != s.truth[0];
      win += good;
      loss += before;
      if (six) {
        ++changed6;
        win6 += good;
        loss6 += before;
        net += int(good) - int(before);
      }
    }
    auto h = s.d.h;
    bool here = s.at(s.x(), h), old = s.at(s.y(), h);
    slot += here;
    stay += old;
    both += here && old;
    displaced += s.at(s.x(), h ? h - 1 : 1);
    correct_lead +=
        std::equal(s.truth.begin(), s.truth.begin() + h, s.proposed.begin());
  }
  void show(const std::string &key) {
    close();
    std::cout << key;
    for (auto v :
         {n,        pages, n6,   changed, changed6,  first,       win1,
          loss1,    win,   loss, right6,  win6,      loss6,       positive,
          negative, slot,  stay, both,    displaced, correct_lead})
      std::cout << '\t' << v;
    std::cout << '\n';
  }
};
struct Scores {
  Text train, target;
  File<Literal> one;
  File<Id> pages, overlap, novelty;
  Id known;
  Id row = 0;
  std::map<std::string, Tab> table;
  explicit Scores(Source s)
      : train(s.index()), target(s.target()), one(s.table("literal", "one")),
        pages(s.target() / "pages"), overlap(s.table("overlap", "rows")),
        novelty(s.table("overlap", "six")),
        known(std::filesystem::file_size(s.index() / "counts") / 4 - 1) {}
  Situation read(const Pair &d) {
    Id i = d.number;
    while (target.starts[row + 1] - row - 3 <= i)
      ++row;
    Id pos = i + row + 2, cut = pos - target.starts[row] + 1;
    auto text = train.words.view();
    auto line = target.row(row);
    auto choice = spell(moved(text, d), line.first(cut));
    bool unknown = std::ranges::any_of(line.subspan(d.x, d.w),
                                       [&](Id s) { return s >= known; });
    return {d,
            text,
            line,
            pages[row],
            cut,
            one[i].answer(text, false),
            choice,
            after(target.words.view(), pos),
            !overlap[2 * row] && !overlap[2 * row + 1],
            !novelty[i],
            row > 0 && pages[row - 1] == pages[row],
            unknown};
  }
  void show() {
    std::cout << "group\tn\tpages\tn6\tchanged\tchanged6\tchanged1\tgain1\tloss"
                 "1\tgain_end\tloss_end"
                 "\tright6\tgain6\tloss6\tup\tdown\tX\tY\tboth\tnearX\tlead\n";
    for (auto &[key, a] : table)
      a.show(key);
  }
};
} // namespace shorter
