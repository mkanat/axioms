// Compare the altered answer and both controls on exactly the same prompts.
#include "../../counts.hpp"
#include "construct.hpp"
#include <iostream>

namespace {
using namespace movement;
constexpr std::array strata{"active",        "clear_plain", "alphabetic",
                            "clear_letters", "new_six",     "unseen",
                            "genuine_shift", "clear_shift"};
struct Outcome {
  Part answer;
  Id real;
  bool fresh, clean;
  Outcome(Span left, const Trial &t, Id overlap, const Row &row)
      : answer{}, real(std::min<size_t>(6 - t.h, left.size())), fresh(!overlap),
        clean(row.plain && row.clear) {
    std::copy_n(left.begin(), real, answer.begin());
    require((overlap == missing) == (real < 6 - t.h),
            "Wrong six-position offset");
  }
};
struct Contrast {
  Id n{}, moved{}, articles{}, previous = missing;
  Id ordinary{}, kept{}, shifted{}, win{}, loss{}, win_shift{}, loss_shift{},
      win_base{}, loss_base{};
  Id slot{}, correct{}, prior{}, origin{}, wrong_offset{}, ww{}, lw{}, wshift{},
      lshift{};
  void add(const Row &r, const Outcome &o, const Entry &e, Part base) {
    articles += previous != r.page;
    previous = r.page;
    ++n;
    bool b = base == o.answer;
    bool x = e.changed == o.answer;
    bool y = e.kept == o.answer;
    bool z = e.shifted == o.answer;
    ordinary += b;
    moved += x;
    kept += y;
    shifted += z;
    win += x && !y;
    loss += !x && y;
    win_shift += x && !z;
    loss_shift += !x && z;
    win_base += x && !b;
    loss_base += !x && b;
    if (e.j < o.real) {
      ++slot;
      auto wanted = o.answer[e.j];
      bool right = e.changed[e.j] == wanted, old = e.kept[e.j] == wanted,
           shift = e.shifted[e.j] == wanted;
      correct += right;
      origin += old;
      prior += base[e.j] == wanted;
      wrong_offset += shift;
      ww += right && !old;
      lw += !right && old;
      wshift += right && !shift;
      lshift += !right && shift;
    }
  }
  static void header(std::ostream &out) {
    out << "\tn\tarticles\tcombined\tmoved\tkept\tshifted\tbeat_kept\tlost_"
           "kept\tbeat_shifted"
           "\tlost_shifted\tbeat_combined\tlost_combined\treal_slots\tmoved_"
           "word\tordinary_word"
           "\tkept_word\tshifted_word\tbeat_kept_word\tlost_kept_word\tbeat_"
           "shifted_word\tlost_shifted_word\n";
  }
  void write(std::ostream &out) const {
    require(moved + loss == kept + win &&
                moved + loss_shift == shifted + win_shift &&
                moved + loss_base == ordinary + win_base &&
                correct + lw == origin + ww &&
                correct + lshift == wrong_offset + wshift,
            "Invalid transfer comparison");
    for (auto v :
         {n,     articles,  ordinary,     moved,    kept,      shifted, win,
          loss,  win_shift, loss_shift,   win_base, loss_base, slot,    correct,
          prior, origin,    wrong_offset, ww,       lw,        wshift,  lshift})
      out << '\t' << v;
    out << '\n';
  }
};
struct Study : References {
  File<Id> exposure;
  Id known;
  Counts all[2][NA][NS];
  Contrast paired[2][NA][NS][strata.size()];
  Study(const Source &s, const std::array<Id, 4> &marks)
      : References(s, marks), exposure(s.table("overlap", "six")),
        known(std::filesystem::file_size(s.dir() / "train" / "letters")) {
    require(exposure.size() == text.tokens(), "Exposure length mismatch");
  }
  void count(const Trial &t, const movement::Written &w,
             std::ostream &examples) {
    require(t.n == w.n && t.h == w.h && t.n >= t.h, "Misaligned proposals");
    auto [left, alpha] = get(t);
    Outcome o(left, t, exposure[t.n - t.h], current);
    auto base = t.ordinary[t.h == 3 ? Combined : NW + Combined];
    for (Id a = 0; a < NA; ++a) {
      auto &e = w.entries[a];
      for (Id g = 0; g < NS; ++g) {
        bool eligible = e.allow & (1u << g);
        bool active = e.used & (1u << g);
        auto actual = active ? e.changed : base;
        all[t.h == 5][a][g].add(current, {eligible, active, o.real == 6 - t.h,
                                          actual == o.answer, base == o.answer,
                                          actual != base,
                                          eligible && e.changed == o.answer});
        if (!active)
          continue;
        auto x = e.changed[e.j], y = e.kept[e.j];
        require(x && y && x != y && e.j < 6 - t.h, "Invalid change");
        bool spelling = letters[x] && letters[y];
        bool shift = e.shifted != e.changed && e.shifted != e.kept;
        std::array groups{true,    o.clean,    spelling, o.clean && spelling,
                          o.fresh, x >= known, shift,    shift && o.clean};
        static_assert(groups.size() == strata.size());
        for (Id i = 0; i < groups.size(); ++i)
          if (groups[i])
            paired[t.h == 5][a][g][i].add(current, o, e, base);
        if (g == Once)
          examples << t.n << '\t' << t.h << '\t' << anchors[a] << '\t'
                   << current.page << '\t' << current.id << '\t'
                   << t.proposal[Copy].distance << '\t' << e.p << '\t' << e.s
                   << '\t' << e.previous << '\t' << e.i << '\t' << e.j << '\t'
                   << e.pages << '\t' << e.runner << '\t' << e.varied << '\t'
                   << e.used << '\t' << o.clean << '\t' << spelling << '\t'
                   << o.fresh << '\t' << (x >= known) << '\t'
                   << (base == o.answer) << '\t' << (actual == o.answer) << '\t'
                   << (e.kept == o.answer) << '\t' << (e.shifted == o.answer)
                   << '\n';
      }
    }
  }
  void run(const Path &ordinary, const Path &issued, const Path &out) {
    File<Trial> trials(ordinary);
    File<movement::Written> choices(issued);
    std::ofstream full(out / "counts.tsv"), detail(out / "changes.tsv"),
        rows(out / "cases.tsv");
    for (auto f : {&full, &detail, &rows})
      f->exceptions(std::ios::failbit | std::ios::badbit);
    rows
        << "n\th\tanchor\tpage\trow\td\tp\ts\tfrom\ti\tj\tvotes\trunner\tvaried"
           "\tused\tclean\tletters\tnew_"
           "six\tunseen\tordinary\tchanged\tkept\tshifted\n";
    Id q = 0;
    for (auto &t : trials.view())
      if (!t.overlap)
        count(t, choices[q++], rows);
    require(q == choices.size(), "Uncounted changes");
    full << "h\tanchor\tgate";
    Counts::header(full);
    detail << "h\tanchor\tgate\tscope";
    Contrast::header(detail);
    for (Id i = 0; i < 2; ++i)
      for (Id a = 0; a < NA; ++a)
        for (Id g = 0; g < NS; ++g) {
          auto emit = [&](std::ostream &f) {
            f << (3 + 2 * i) << '\t' << anchors[a] << '\t' << thresholds[g];
          };
          emit(full);
          all[i][a][g].write(full);
          for (Id k = 0; k < strata.size(); ++k) {
            emit(detail);
            detail << '\t' << strata[k];
            paired[i][a][g][k].write(detail);
          }
        }
    full.close();
    detail.close();
    rows.close();
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 10,
          "Expected base, split, trials, decisions, output and marker IDs");
  std::array<Id, 4> marks;
  for (Id k = 0; k < 4; ++k)
    marks[k] = std::stoul(argv[6 + k]);
  Study study({argv[1], argv[2]}, marks);
  study.run(argv[3], argv[4], argv[5]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
