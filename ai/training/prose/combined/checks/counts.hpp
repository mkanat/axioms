// Compare completed decisions on the same openings. Group the signs by
// article and separately count successes based on nonoverlapping intervals.
#pragma once
#include "tables.hpp"
#include <iomanip>

namespace audit {
constexpr std::array comparisons{"one", "strong", "history"};
enum Method { original, best, article, combined, methods };
using Answers = std::array<Six, methods>;
constexpr std::array labels{"one", "strong", "history", "combined"};

// Compare only the positions belonging to this question. The author
// answer is zero-padded, so width six also checks an earlier End.
inline Id correct(const Six &a, const Six &truth) {
  Id k = 0;
  while (k < 6 && a[k] == truth[k])
    ++k;
  return k;
}

struct Verdict {
  bool changed, before, afterwards;
  Verdict(Id width, const Six &a, const Six &b, const Six &truth)
      : changed(!std::equal(a.begin(), a.begin() + width, b.begin())),
        before(std::equal(a.begin(), a.begin() + width, truth.begin())),
        afterwards(std::equal(b.begin(), b.begin() + width, truth.begin())) {}
};
struct Scores {
  std::array<Verdict, 3> impact;
  Scores(Id width, const Answers &a, const Six &expected)
      : impact{Verdict(width, a[original], a[combined], expected),
               Verdict(width, a[best], a[combined], expected),
               Verdict(width, a[article], a[combined], expected)} {}
};

struct Pair {
  Id n = 0, altered = 0, old_hit = 0, new_hit = 0, gained = 0, lost = 0;
  Id last = pass, pages = 0, up = 0, down = 0;
  int page_delta = 0;
  std::array<int, 10> most{};
  void finish() {
    up += page_delta > 0;
    down += page_delta < 0;
    int shift = page_delta;
    if (shift > most.back()) {
      for (auto &a : most)
        if (shift > a)
          std::swap(shift, a);
    }
    page_delta = 0;
  }
  inline void record(Id page, const Verdict &v) {
    if (page != last) {
      finish();
      last = page;
      ++pages;
    }
    ++n;
    altered += v.changed;
    old_hit += v.before;
    new_hit += v.afterwards;
    gained += v.afterwards && !v.before;
    lost += v.before && !v.afterwards;
    page_delta += int(v.afterwards) - int(v.before);
  }
  static void header(std::ostream &f) {
    f << "n\tpages\tchanged\tbefore\tafter\tgains\tlosses\tup\tdown\tnet\twitho"
         "ut_best\twithout_ten\n";
  }
  void emit(std::ostream &f) {
    finish();
    need(gained + old_hit == lost + new_hit && gained + lost <= altered,
         "Inconsistent gains");
    int net = int(gained) - int(lost), ten = net;
    for (int n : most)
      ten -= n;
    f << n << '\t' << pages << '\t' << altered << '\t' << old_hit << '\t'
      << new_hit << '\t' << gained << '\t' << lost << '\t' << up << '\t' << down
      << '\t' << net << '\t' << net - most.front() << '\t' << ten << '\n';
  }
};
struct Panel {
  std::array<Pair, 3> records{};
  void add(Id page, const Scores &s) {
    for (Id i = 0; i < 3; ++i)
      records[i].record(page, s.impact[i]);
  }
  void emit(std::ostream &f, std::string_view trial, std::string_view scope,
            std::string_view group) {
    if (!records[0].n)
      return;
    for (Id i = 0; i < 3; ++i) {
      f << trial << '\t' << scope << '\t' << group << '\t' << comparisons[i]
        << '\t';
      records[i].emit(f);
    }
  }
  static void header(std::ostream &f) {
    f << "trial\tscope\tgroup\tcomparison\t";
    Pair::header(f);
  }
};
template <size_t N> using Panels = std::array<Panel, N>;
template <size_t N, class Labels>
inline void emit(std::ostream &f, std::string_view trial,
                 std::string_view scope, Panels<N> &data, const Labels &names) {
  for (Id i = 0; i < N; ++i)
    data[i].emit(f, trial, scope, names[i]);
}
template <size_t N>
inline void emit(std::ostream &f, std::string_view trial,
                 std::string_view scope, Panels<N> &data) {
  for (Id i = 0; i < N; ++i)
    data[i].emit(f, trial, scope, std::to_string(i));
}

struct Challenges {
  using Rivals = std::array<std::array<Pair, writers>, writers>;
  Rivals by_rule{};
  std::array<Pair, 2> total{};
  void add(Id page, const Route &r, Id width, const Six &other,
           const Six &chosen, const Six &truth) {
    Verdict outcome(width, other, chosen, truth);
    if (width == 6 && r.source <= strong)
      need(!chosen.front(), "Literal intervened away from End");
    by_rule[r.source][r.other].record(page, outcome);
    total[r.source <= strong].record(page, outcome);
  }
  void emit(std::ostream &f, std::string_view question) {
    for (Id i = 0; i < 2; ++i) {
      if (!total[i].n)
        continue;
      f << question << '\t' << (i ? "protected" : "earliest") << "\tany\t";
      total[i].emit(f);
    }
    for (Id i = 0; i < writers; ++i)
      for (Id j = 0; j < writers; ++j) {
        Pair &x = by_rule[i][j];
        if (!x.n)
          continue;
        f << question << '\t' << names[i] << '\t' << names[j] << '\t';
        x.emit(f);
      }
  }
};
inline std::ofstream output(const Path &path) {
  std::ofstream f(path);
  f.exceptions(std::ios::badbit | std::ios::failbit);
  return f;
}
} // namespace audit
