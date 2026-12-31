// Score already generated ballots under the declaration order in selection.md.
// Only compare pairs named on the command line. No witness votes change.
#include "gap/score.hpp"
#include "records.hpp"
#include <iostream>

namespace {
using namespace joint_writer;
using gap_scoring::Adjustments;
using gap_scoring::Panel;
using gap_scoring::Total;

struct Scores {
  Span text;
  bool whole, paired;
  Preference chosen;
  Adjustments base;
  Total total;
  std::array<Panel, controls> rare;
  std::array<Panel, ::gap::policies> gap;
  std::array<Panel, orders> both;

  Scores(Span data, const Path &strong, bool w, bool phase, Preference pref)
      : text(data), whole(w), paired(phase), chosen(pref), base(strong) {}
  void observe(Id i, Id page, Reply answer, bool six, const Literal &a,
               Facts facts) {
    Reply ref = base.reuse(i, a.answer(text, !whole));
    if (whole && !six)
      return;
    auto same = [&](const Reply &x, const Reply &y) {
      return whole ? x == y : x.front() == y.front();
    };
    bool before = same(ref, answer);
    total.consider(before);
    if (!facts.one_earlier && !facts.free)
      return;
    auto proposals = facts.proposals(a, whole);
    auto count = [&](auto &panels, const auto &sites) {
      for (Id j = 0; j < sites.size(); ++j) {
        Id site = sites[j];
        if (!site)
          continue;
        Reply option = after(text, site - 1);
        panels[j].add(page, before, same(option, answer), !same(ref, option));
      }
    };
    if (paired)
      count(both, proposals.pairs(text, chosen, whole));
    else {
      count(rare, proposals.rare);
      count(gap, proposals.gap);
    }
  }

  void done() {
    base.done();
    auto report = [&](const char *name, auto &panels, const auto &names) {
      for (Id j = 0; j < panels.size(); ++j)
        panels[j].show(std::cout, whole, name, names[j], total);
    };
    if (paired)
      report("both", both, order_names);
    else {
      report("rare", rare, policies);
      report("gap", gap, ::gap::labels);
    }
  }
};

void run(Source s, const Path &rows, const Path &forecasts, const Path &first,
         const Path &six, bool paired, Preference a, Preference b) {
  File<Id> words(s.index() / "text"), pages(s.target() / "pages");
  Text actual(s.target());
  File<Literal> one(s.table("literal", "one"));
  require(pages.size() == actual.rows() && one.size() == actual.tokens(),
          "Incompatible input");
  Ballots input(rows, forecasts);
  Scores column(words.view(), first, false, paired, a);
  Scores whole(words.view(), six, true, paired, b);
  for (Id r = 0; r < actual.rows(); ++r) {
    auto line = actual.row(r);
    for (Id cut = 1; cut <= line.size(); ++cut) {
      Id p = actual.starts[r] + cut - 1;
      Id i = p - r - 2;
      auto ballot = input.read(i);
      auto target = after(actual.words.view(), p);
      bool enough = line.size() - cut >= horizon;
      column.observe(i, pages[r], target, enough, one[i], ballot);
      whole.observe(i, pages[r], target, enough, one[i], ballot);
    }
  }
  input.finish();
  Panel::header(std::cout);
  column.done();
  whole.done();
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 7 || argc == 11,
          "Expected base split rows forecasts first six [r1 g1 r6 g6]");
  Preference a{}, b{};
  if (argc == 11) {
    a = {policy_index(argv[7]), ::gap::lookup(argv[8]), rare_only};
    b = {policy_index(argv[9]), ::gap::lookup(argv[10]), rare_only};
  }
  run({argv[1], argv[2]}, argv[3], argv[4], argv[5], argv[6], argc == 11, a, b);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
