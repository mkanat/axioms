// Each outcome compares two alternatives at one actual cut.
// Raw files use request + 1 to distinguish request zero from no witness.
#pragma once
#include "../gap/score.hpp"
#include <ostream>

namespace alternatives {
using namespace prose;
struct Support {
  Id pages = 0, answers = 0, author = 0, before = 0, after = 0, first = 0,
     nearby = 0, first_old = 0, first_new = 0;
};
struct Record {
  Id i = 0, page = 0, flags = 0;
  Support all{}, clear{};
};
static_assert(sizeof(Record) == 21 * sizeof(Id));
enum Flag : Id {
  initial = 1,
  novel = 2,
  letters = 4,
  old_hit = 8,
  new_hit = 16,
  clean = 32,
  first_miss = 64
};
struct Extra {
  bool same_author = false, other_author = false, other_old = false,
       other_new = false;
};
struct Row {
  Record record;
  std::array<Extra, 2> extra;
};

struct Count {
  Id n = 0, last = missing, pages = 0, before = 0, after = 0, gains = 0,
     losses = 0, up = 0, down = 0;
  int delta = 0;
  void finish() {
    up += delta > 0;
    down += delta < 0;
    delta = 0;
  }
  void add(Id page, bool old, bool now) {
    if (last != page) {
      finish();
      last = page;
      ++pages;
    }
    ++n;
    before += old;
    after += now;
    gains += now && !old;
    losses += old && !now;
    delta += int(now) - int(old);
  }
};
constexpr std::array labels{"all",          "miss",
                            "repeated",     "repeated_miss",
                            "alternative",  "alternative_miss",
                            "new",          "new_miss",
                            "new_repeated", "new_repeated_miss",
                            "letters",      "letters_miss",
                            "first_change", "first_miss",
                            "old_miss",     "new_answer_miss"};
constexpr std::array questions{"author",
                               "other",
                               "two_others",
                               "either",
                               "author_or_two",
                               "earliest",
                               "matched",
                               "displaced",
                               "old_exact_over_displaced",
                               "new_exact_over_displaced",
                               "author_exact_over_displaced"};
struct Table {
  std::array<std::array<Count, questions.size()>, labels.size()> cells{};
  void observe(const Record &r, Support s, Extra e) {
    Id f = r.flags;
    bool a = f & old_hit, b = f & new_hit, miss = !a && !b;
    bool repeated = s.pages, different = s.answers > Id(bool(s.author));
    bool fresh = f & novel, alpha = f & letters;
    bool first_old = s.first && s.first == s.first_old;
    bool first_new = s.first && s.first == s.first_new;
    std::array take{true,
                    miss,
                    repeated,
                    repeated && miss,
                    different,
                    different && miss,
                    fresh,
                    fresh && miss,
                    fresh && repeated,
                    fresh && repeated && miss,
                    alpha,
                    alpha && miss,
                    bool(f & initial),
                    bool(f & first_miss),
                    !a,
                    !b};
    static_assert(take.size() == labels.size());
    for (size_t j = 0; j < take.size(); ++j)
      if (take[j]) {
        auto &c = cells[j];
        c[0].add(r.page, a, b);
        c[1].add(r.page, s.before, s.after);
        c[2].add(r.page, s.before >= 2, s.after >= 2);
        c[3].add(r.page, a || s.before, b || s.after);
        c[4].add(r.page, a || s.before >= 2, b || s.after >= 2);
        if (s.first)
          c[5].add(r.page, first_old, first_new);
        if (s.nearby) {
          c[6].add(r.page, first_old, first_new);
          c[7].add(r.page, e.other_old, e.other_new);
          c[8].add(r.page, e.other_old, first_old);
          c[9].add(r.page, e.other_new, first_new);
          c[10].add(r.page, e.other_author, e.same_author);
        }
      }
  }
  void show(std::ostream &out, const char *scope) {
    for (Id j = 0; j < labels.size(); ++j)
      for (Id k = 0; k < questions.size(); ++k) {
        auto &c = cells[j][k];
        if (!c.n)
          continue;
        c.finish();
        require(c.before + c.gains == c.after + c.losses &&
                    c.up + c.down <= c.pages,
                "Incorrect paired counts");
        out << scope << '\t' << labels[j] << '\t' << questions[k] << '\t' << c.n
            << '\t' << c.pages << '\t' << c.before << '\t' << c.after << '\t'
            << c.gains << '\t' << c.losses << '\t' << c.up << '\t' << c.down
            << '\n';
      }
  }
};
} // namespace alternatives
