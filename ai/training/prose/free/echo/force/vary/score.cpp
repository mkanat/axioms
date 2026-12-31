// The measured units are opportunities for one opening, with the nearest
// earlier G fixed before training. End can occur in any ordinary reply.
#include "../counts.hpp"
#include "choose.hpp"
#include <iostream>

namespace {
using namespace vary;
struct Context {
  const Decision &t;
  Id column, width;
  Part ordinary, previous, goal{};
  bool real;
  Context(const Decision &d, Span text, Id c)
      : t(d), column(c), width(c ? 1 : 6 - d.h), ordinary(d.ordinary[c]),
        previous(d.parent[c]), real(text.size() >= width) {
    std::copy_n(text.begin(), std::min<size_t>(width, text.size()),
                goal.begin());
  }
  bool same(const Part &a, const Part &b) const {
    return std::equal(a.begin(), a.begin() + width, b.begin());
  }
  Part reply(Id k, Id gate) const {
    return t.choice[k].reply(gate, column, ordinary);
  }
  Observation measure(Id k, Id gate) const {
    auto &x = t.choice[k];
    bool eligible = x.eligible & (1u << gate);
    auto trial = reply(k, gate);
    return {eligible,
            x.active(gate, column),
            real,
            same(trial, goal),
            same(ordinary, goal),
            !same(trial, ordinary),
            eligible && same(x.leader(gate).words, goal)};
  }
};
struct Pair {
  Id n{}, pages{}, current = missing;
  Id a{}, b{}, changed{}, both{}, gain{}, loss{}, first_gain{}, first_loss{},
      up{}, down{};
  int balance = 0;
  void close() {
    up += balance > 0;
    down += balance < 0;
  }
  void add(const Row &r, const Context &s, Part t, Part old) {
    ++n;
    bool right = s.same(t, s.goal), base = s.same(old, s.goal);
    int diff = int(right) - int(base);
    if (current != r.page) {
      ++pages;
      close();
      current = r.page;
      balance = 0;
      first_gain += diff > 0;
      first_loss += diff < 0;
    }
    a += right;
    b += base;
    gain += diff > 0;
    loss += diff < 0;
    balance += diff;
    both += right && base;
    changed += !s.same(t, old);
  }
  void write(std::ostream &out) {
    close();
    require(b + gain == a + loss && changed >= gain + loss &&
                a == both + gain && b == both + loss,
            "Bad paired scores");
    for (auto x : {n, pages, b, a, changed, both, gain, loss, first_gain,
                   first_loss, up, down})
      out << '\t' << x;
    out << '\n';
  }
};

constexpr std::array scopes{"clear_plain",
                            "plain",
                            "sparse",
                            "marker",
                            "alphabetic_clear",
                            "disjoint_targets",
                            "head",
                            "no_intact",
                            "no_intact_clear",
                            "conflicting",
                            "repeat_winner",
                            "alternate_winner",
                            "earlier_end",
                            "different_origins"};
constexpr std::array lens_checks{Same, OtherGap, Aligned};
// Same and Aligned versus controls, with the original Combined fallback
// retained independently on either side.
constexpr Id prior = NL;
constexpr std::array<std::pair<Id, Id>, 10> pairs{{{Same, prior},
                                                   {AllShifts, prior},
                                                   {Same, AllShifts},
                                                   {Same, Neighbors},
                                                   {Same, OtherShifts},
                                                   {Aligned, Same},
                                                   {Aligned, OtherGap},
                                                   {Aligned, Rotated},
                                                   {Aligned, Bag},
                                                   {Aligned, Edges}}};
constexpr std::array pair_scopes{"all", "clear_plain", "no_intact_clear",
                                 "both_active", "both_active_clear"};
constexpr std::array independent{
    "all",         "clear_plain",     "no_intact_clear",  "alone",
    "alone_clear", "alone_first",     "alone_pivotal",    "alone_different",
    "raw_alone",   "raw_alone_clear", "raw_pivotal_clear"};

struct Results {
  Counts total[2][NL][NG];
  Counts detail[2][lens_checks.size()][scopes.size()];
  Pair head[2][pairs.size()][pair_scopes.size()];
  Counts separate[2][independent.size()];
  Id previous = missing, last = missing;

  void rival(const Row &r, const Context &s, bool clean, bool fresh, Id g) {
    for (Id i = 0; i < pairs.size(); ++i) {
      auto [newer, old] = pairs[i];
      auto first = s.reply(newer, g),
           second = old == prior ? s.previous : s.reply(old, g);
      bool active = s.t.choice[newer].active(g, s.column) &&
                    (old == prior ? bool(s.t.parent_used & (1u << s.column))
                                  : s.t.choice[old].active(g, s.column));
      std::array take{true, clean, clean && fresh, active, active && clean};
      static_assert(take.size() == pair_scopes.size());
      for (Id j = 0; j < take.size(); ++j)
        if (take[j])
          head[g][i][j].add(r, s, first, second);
    }
  }

  void uniqueness(const Row &r, const Context &s, bool clean, bool fresh,
                  Id gate, std::ostream &examples) {
    auto &t = s.t;
    auto selected = s.reply(Aligned, gate);
    if (selected == s.ordinary || selected == t.repeated)
      return;
    bool alone = true, raw = true;
    bool word = selected[0] != s.ordinary[0] && selected[0] != t.repeated[0];
    for (Id k = 0; k < NL; ++k)
      if (k != Aligned) {
        auto other = s.reply(k, gate);
        alone &= selected != other;
        word &= selected[0] != other[0];
        const auto &winner = t.choice[k].pages;
        raw &= !winner.votes || selected != winner.words;
      }
    require(!raw || alone, "A reported competitor has no raw winner");
    bool pivotal = t.changed[gate];
    bool distinct = t.active_alternative[gate];
    std::array keep{true,
                    clean,
                    clean && fresh,
                    alone,
                    alone && clean && fresh,
                    alone && word,
                    alone && pivotal,
                    alone && distinct,
                    raw,
                    raw && clean && fresh,
                    raw && clean && fresh && pivotal};
    static_assert(keep.size() == independent.size());
    for (Id i = 0; i < keep.size(); ++i)
      if (keep[i])
        separate[gate][i].add(r, s.measure(Aligned, gate));
    auto leader = t.choice[Aligned].pages;
    examples << t.n << '\t' << t.h << '\t' << gates[gate] << '\t' << r.page
             << '\t' << r.id << '\t' << t.d << '\t' << clean << '\t' << fresh
             << '\t' << alone << '\t' << raw << '\t' << word << '\t'
             << t.changed[gate] << '\t' << t.active_alternative[gate] << '\t'
             << leader.p << '\t' << leader.votes << '\t'
             << s.same(s.ordinary, s.goal) << '\t' << s.same(selected, s.goal)
             << '\n';
  }

  void add(const Row &r, const Decision &t, Span left, bool letters,
           std::ostream &examples) {
    for (Id c = t.h == 5; c < 2; ++c) {
      Context s(t, left, c);
      for (Id k = 0; k < NL; ++k)
        for (Id g = 0; g < NG; ++g)
          total[c][k][g].add(r, s.measure(k, g));
    }
    Context s(t, left, t.h == 5);
    bool clear = r.plain && r.clear;
    bool fresh = !t.choice[LiteralGap].placements;
    bool disjoint = last != r.id || t.n - previous >= 6 - t.h;
    if (disjoint) {
      previous = t.n;
      last = r.id;
    }
    for (Id g = 0; g < 2; ++g) {
      for (Id j = 0; j < lens_checks.size(); ++j) {
        Id k = lens_checks[j];
        auto &vote = t.choice[k];
        auto o = s.measure(k, g);
        bool repeated = vote.pages.words == t.repeated;
        std::array subset{clear,
                          r.plain,
                          !r.marker && !r.plain,
                          r.marker,
                          clear && letters,
                          disjoint,
                          bool(t.head),
                          fresh,
                          clear && fresh,
                          vote.replies > 1,
                          o.supported && repeated,
                          o.supported && !repeated,
                          o.supported && !vote.pages.words[s.width - 1],
                          o.supported &&
                              vote.pages.words != t.ordinary[s.column] &&
                              vote.pages.words != t.parent[s.column]};
        static_assert(subset.size() == scopes.size());
        for (Id i = 0; i < subset.size(); ++i)
          if (subset[i])
            detail[g][j][i].add(r, o);
      }
      rival(r, s, clear, fresh, g);
      uniqueness(r, s, clear, fresh, g, examples);
    }
  }

  void print(Id h, std::ostream &full, std::ostream &comparisons,
             std::ostream &alone) {
    auto header = [&](std::ostream &out, Id c, Id k, Id g, const char *scope) {
      out << h << '\t' << (c ? "next" : "through") << '\t' << lenses[k] << '\t'
          << gates[g] << '\t' << scope;
    };
    for (Id c = h == 5; c < 2; ++c)
      for (Id k = 0; k < NL; ++k)
        for (Id g = 0; g < NG; ++g) {
          header(full, c, k, g, "all");
          total[c][k][g].write(full);
        }
    for (Id g = 0; g < 2; ++g) {
      for (Id j = 0; j < lens_checks.size(); ++j)
        for (Id i = 0; i < scopes.size(); ++i) {
          header(full, h == 5, lens_checks[j], g, scopes[i]);
          detail[g][j][i].write(full);
        }
      for (Id j = 0; j < pairs.size(); ++j)
        for (Id i = 0; i < pair_scopes.size(); ++i) {
          auto [x, y] = pairs[j];
          header(comparisons, h == 5, x, g, pair_scopes[i]);
          comparisons << '\t' << (y == prior ? "exact" : lenses[y]);
          head[g][j][i].write(comparisons);
        }
      for (Id i = 0; i < independent.size(); ++i) {
        header(alone, h == 5, Aligned, g, independent[i]);
        separate[g][i].write(alone);
      }
    }
  }
};

struct Study : References {
  using References::References;
  Results results[2];
  void run(const Path &source, const Path &folder) {
    File<Decision> decisions(source);
    std::ofstream examples(folder / "cases.tsv"), full(folder / "counts.tsv"),
        comparisons(folder / "contrasts.tsv"), alone(folder / "interval.tsv");
    for (auto stream : {&examples, &full, &comparisons, &alone})
      stream->exceptions(std::ios::badbit | std::ios::failbit);
    examples
        << "n\th\tgate\tpage\trow\td\tclear_plain\tno_intact\talone\traw_"
           "alone\talone_word"
           "\tpivotal_mask\talternative_mask\torigin\tpages\tprior\tright\n";
    for (auto &t : decisions.view()) {
      require(t.h == 3 || t.h == 5, "Unexpected question");
      auto [left, letters] = get(t);
      results[t.h == 5].add(current, t, left, letters, examples);
    }
    for (auto stream : {&full, &comparisons, &alone})
      *stream << "h\tendpoint\tpositions\tgate\tscope";
    Counts::header(full);
    Counts::header(alone);
    comparisons << "\tother\tn\tarticles\tbase\ttrial\tchanged\tboth\tgains\tlo"
                   "sses\tfirst_gain"
                   "\tfirst_loss\tup\tdown\n";
    for (Id i = 0; i < 2; ++i)
      results[i].print(3 + 2 * i, full, comparisons, alone);
    for (auto stream : {&examples, &full, &comparisons, &alone})
      stream->close();
    std::cout << decisions.size() << " interval elections counted\n";
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 9,
          "Expected base, split, choices, output and four marker IDs");
  std::array<Id, 4> marks;
  for (Id k = 0; k < 4; ++k)
    marks[k] = std::stoul(argv[5 + k]);
  Study study({argv[1], argv[2]}, marks);
  study.run(argv[3], argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
