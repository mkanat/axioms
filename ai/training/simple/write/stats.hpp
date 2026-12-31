// Keep opportunities, gains, losses and article concentration together.
#pragma once
#include "compose.hpp"
#include "seen.hpp"
#include <cmath>
#include <iomanip>
namespace prose_pair {
struct Observation {
  Id page, cut, state, available, exposed;
  Row source, target_row, context, goal;
  bool shared, novel, any_lexeme;
};
constexpr Id old_training = 1, old_source = 2, old_opening = 4;
struct Counts {
  Id n = 0, base = 0, hits = 0, changes = 0, win = 0, loss = 0;
  Id page = pass, pages = 0, up = 0, down = 0, cases = 0;
  int delta = 0, largest = 0, smallest = 0;
  double xx = 0, xy = 0, yy = 0, average = 0;
  void finish() {
    if (!cases)
      return;
    ++pages;
    up += delta > 0;
    down += delta < 0;
    largest = std::max(largest, delta);
    smallest = std::min(smallest, delta);
    xx += double(cases) * cases;
    xy += double(cases) * delta;
    yy += double(delta) * delta;
    average += double(delta) / cases;
    cases = 0;
    delta = 0;
  }
  void add(Id p, bool ok, bool former, bool changed) {
    if (p != page) {
      finish();
      page = p;
    }
    ++n;
    ++cases;
    base += former;
    hits += ok;
    changes += changed;
    win += ok && !former;
    loss += former && !ok;
    delta += int(ok) - int(former);
  }
  void show(std::ostream &out) {
    finish();
    check(base + win == hits + loss && win + loss <= changes,
          "Broken comparison");
    double rate = (double(hits) - base) / n;
    double se =
        pages < 2
            ? 0
            : std::sqrt(std::max(0.0, (yy - 2 * rate * xy + rate * rate * xx) *
                                          pages / (pages - 1))) /
                  n;
    out << '\t' << n << '\t' << base << '\t' << hits << '\t' << changes << '\t'
        << win << '\t' << loss << '\t' << pages << '\t' << up << '\t' << down
        << '\t' << largest << '\t' << smallest << '\t' << std::fixed
        << std::setprecision(7) << rate * 100 << '\t' << se * 100 << '\t'
        << average * 100 / pages << '\n';
  }
};
enum Trial : Id {
  first_word,
  real,
  two_words,
  three_words,
  six_words,
  through,
  stop_now,
  shorter,
  lexical,
  groups
};
constexpr std::array measure{"next",    "next_real", "two",   "three",  "six",
                             "through", "end",       "short", "letters"};
struct Score {
  Id h = 0;
  bool ended = false;
  Score(Row answer, Row goal) {
    while (h < answer.size() && h < goal.size() && answer[h] == goal[h])
      ++h;
    ended = h == goal.size() && h < answer.size() && answer[h] == end;
  }
  bool full() const { return h >= six || ended; }
};
struct Pairing {
  std::array<Counts, groups> total;
  void add(const Observation &t, Row a, Row b, bool complete) {
    auto p = t.page, n = t.available;
    Id d = 0;
    while (d < a.size() && d < b.size() && a[d] == b[d])
      ++d;
    if (d && d < a.size() && (a[d - 1] == end || a[d - 1] == pass))
      d = a.size();
    Score x(a, t.goal), y(b, t.goal);
    bool first = x.h || x.ended, second = y.h || y.ended;
    total[first_word].add(p, first, second, d < 1);
    if (!n)
      total[stop_now].add(p, first, second, d < 1);
    else
      total[real].add(p, first, second, d < 1);
    if (!complete)
      return;
    if (n >= 2)
      total[two_words].add(p, x.h >= 2, y.h >= 2, d < 2);
    if (n >= 3)
      total[three_words].add(p, x.h >= 3, y.h >= 3, d < 3);
    if (n >= 6) {
      total[six_words].add(p, x.h >= 6, y.h >= 6, d < 6);
      if (t.any_lexeme)
        total[lexical].add(p, x.h >= 6, y.h >= 6, d < 6);
    } else
      total[shorter].add(p, x.ended, y.ended, d < 6);
    total[through].add(p, x.full(), y.full(), d < 6);
  }
};
struct Exposure {
  Id n = 0, real_outputs = 0, real_author = 0, same = 0;
  std::array<Id, 8> author{}, issued{}, exact_author{}, exact_issued{};
  Id borrowed = 0, missed = 0, left = 0, foreign = 0, right = 0;
  Id premature = 0, late = 0, correct_end = 0, abstained = 0;
  void add(const Observation &t, Row answer, const Search &index, Id common) {
    ++n;
    if (answer[0] == pass)
      ++abstained;
    if (answer[0] == end) {
      if (t.available)
        ++premature;
      else
        ++correct_end;
    } else if (!t.available)
      ++late;
    if (t.available < six)
      return;
    ++real_author;
    ++author[t.exposed];
    bool correct = std::ranges::equal(answer, t.goal.first(six));
    exact_author[t.exposed] += correct;
    bool complete = common >= six;
    Id mask = 0;
    if (complete) {
      ++real_outputs;
      bool src = contained(t.source, answer),
           pre = contained(t.context, answer);
      mask = (index.includes(answer) ? old_training : 0) |
             (src ? old_source : 0) | (pre ? old_opening : 0);
      ++issued[mask];
      exact_issued[mask] += correct;
      if (correct)
        check(t.exposed == mask, "Mismatched exact exposures");
    }
    same += correct;
    bool used = mask & old_source, available = t.exposed & old_source;
    borrowed += used && !available;
    missed += !used && available;
    left += used && available;
    foreign += !used && !available;
    right += used && correct;
  }
  void show(std::ostream &out, std::string_view key, Method m) const {
    out << key << '\t' << names[m];
    for (auto n :
         {this->n, real_author, real_outputs, same, borrowed, missed, left,
          foreign, right, premature, late, correct_end, abstained})
      out << '\t' << n;
    for (auto a : {author, issued, exact_author, exact_issued})
      for (auto x : a)
        out << '\t' << x;
    out << '\n';
  }
};
struct Table {
  std::map<std::tuple<std::string_view, Method, Method>, Pairing> scores;
  std::map<std::pair<std::string_view, Method>, Exposure> seen;
  Pairing &row(std::string_view tag, Method m, Method other) {
    return scores[{tag, m, other}];
  }
  void output(const std::string &path) {
    std::ofstream out(path + ".effects.tsv");
    out << "group\tmethod\tcomparison\tquestion\tn\tbase\thits\tchanges\tgain\t"
           "loss\tpages\tup\tdown"
           "\tmax\tmin\tpoints\tcluster_se\tarticle_points\n";
    for (auto &[key, entry] : scores) {
      auto [tag, m, b] = key;
      for (Id i = 0; i < groups; ++i)
        if (entry.total[i].n) {
          out << tag << '\t' << names[m] << '\t' << names[b] << '\t'
              << measure[i];
          entry.total[i].show(out);
        }
    }
    out.close();
    check(out.good(), "Cannot write effects");
    std::ofstream exposures(path + ".exposure.tsv");
    exposures << "group\tmethod\tcuts\treal_six\tsix_"
                 "written\texact\tovercopy\tundercopy\tboth\tneither"
                 "\tcopy_exact\tpremature\tlate\tend_hit\tabstain";
    for (auto field : {"author", "issued", "correct", "recovered"})
      for (Id i = 0; i < 8; ++i)
        exposures << '\t' << field << '_' << i;
    exposures << '\n';
    for (auto &[key, entry] : seen)
      entry.show(exposures, key.first, key.second);
    exposures.close();
    check(exposures.good(), "Cannot write exposure");
  }
};
} // namespace prose_pair
