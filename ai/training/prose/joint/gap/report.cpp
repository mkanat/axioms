// Compare controls at all eligible positions and record the corresponding
// all-cut totals if all other cuts retain the stated literal comparison.
#include "score.hpp"
#include <iostream>
#include <map>

namespace {
using namespace gap_scoring;

struct Results {
  bool whole, has_strong;
  Id chosen, earlier = missing, first_diff = missing;
  Span text;
  File<uint8_t> alphabet;
  Adjustments stronger, filed;
  std::array<Panel, policies> variants, enhanced;
  std::map<Name, Panel> panels;
  Total all_old, all_selected;
  Panel control, compare;
  Id given = 0, arrived = 0;

  Results(Source s, Span input, const Path &work, Path ref, bool w, Id rule)
      : whole(w), has_strong(std::filesystem::file_size(ref) != 0),
        chosen(rule), text(input), alphabet(s.target() / "letters"),
        stronger(ref),
        filed(work / (std::string(labels[rule]) + (w ? ".whole" : ".column"))) {
  }

  void observe(Id request, Check c, Literal a, Literal b, const Answer *row,
               bool clear, bool new_six, bool joined_new, Id lower) {
    bool called = filed.at < filed.changes.size() &&
                  filed.changes[filed.at].number == request;
    if (called)
      ++given;
    auto literal = a.answer(text, !whole);
    auto better = stronger.reuse(request, literal);
    auto record = filed.reuse(request, literal);
    Id current = row ? choose(*row, a, whole)[chosen] : 0;
    if (called != bool(current) || (current && record != after(text, current)))
      throw std::runtime_error("Different filed proposals");
    if (whole && !c.six)
      return;
    auto same = [&](Reply x, Reply y) { return c.same(x, y, whole); };
    auto hit = [&](Reply proposed) { return same(proposed, c.truth); };
    bool base = hit(literal), high = hit(better), scored = hit(record);
    all_old.consider(base);
    all_selected.consider(high);
    control.add(c.page, base, high, !same(literal, better));
    auto other = b.answer(text, !whole);
    compare.add(c.page, base, hit(other), !same(literal, other));
    auto take = [&](Name key) {
      panels[key].add(c.page, base, scored, !same(literal, record));
    };
    if (clear)
      take("clear");
    if (new_six)
      take("no_six");
    if (joined_new)
      take("new_join");
    if (alphabet[c.truth[0]])
      take("word");
    if (lower)
      take("searched");
    if (!row)
      return;
    auto options = choose(*row, a, whole);
    for (Id i = 0; i < policies; ++i) {
      Id p = options[i];
      if (!p)
        continue;
      auto y = after(text, p);
      bool yes = hit(y);
      variants[i].add(c.page, base, yes, !same(literal, y));
      if (has_strong)
        enhanced[i].add(c.page, high, yes, !same(better, y));
    }
    if (!called)
      return;
    ++arrived;
    take("issued");
    if (clear)
      take("issued_clear");
    if (earlier != c.page) {
      take("first_page");
      earlier = c.page;
    }
    if (!same(literal, record) && first_diff != c.page) {
      take("first_change");
      first_diff = c.page;
    }
    if (alphabet[c.truth[0]])
      take("issued_word");
    if (whole &&
        std::ranges::all_of(c.truth, [&](Id x) { return alphabet[x]; }))
      take("issued_six_letters");
    if (c.cut >= 5 && joined_new)
      take("issued_new_join");
    if (!c.truth[0])
      take("actual_end");
    if (!record[0])
      take("issued_end");
    if (!a.width)
      take("unknown_last");
    if (a.flags & (whole ? 1 : 4))
      take("prior_tie");
    auto &best = row->choices[joint];
    if (!best.empty()) {
      if (!best.d)
        take("different_gaps");
      else if (best.d == a.width + 1)
        take("gap_before");
      else
        take("gap_within");
      if (best.length == a.width + 2)
        take("one_more");
      if (best.length == a.width + 3)
        take("two_more");
      if (best.length >= a.width + 4)
        take("three_more");
      if (best.flags & (whole ? 1 : 4))
        take("new_tie");
      if (best.n == 1)
        take("single_site");
      if ((whole ? best.votes : best.first_votes) >= 2)
        take("repeated");
    }
  }
  void finish() {
    stronger.done();
    filed.done();
    for (Id j = 0; j < policies; ++j) {
      variants[j].show(std::cout, whole, "against_one", labels[j], all_old);
      if (has_strong)
        enhanced[j].show(std::cout, whole, "against_strong", labels[j],
                         all_selected);
    }
    if (has_strong)
      control.show(std::cout, whole, "literal", "strong", all_old);
    compare.show(std::cout, whole, "literal", "three", all_old);
    for (auto &[name, panel] : panels)
      panel.show(std::cout, whole, name, labels[chosen], all_old);
    require(arrived == variants[chosen].n && arrived == panels["issued"].n,
            "Wrong number of assigned forecasts");
    std::cerr << (whole ? 6 : 1) << " horizon " << given << " assigned "
              << arrived << " scored\n";
  }
};

void run(Source s, const Path &work, Path first_ref, Path six_ref, Id first,
         Id whole) {
  Text train(s.index()), target(s.target());
  File<Answer> replies(work / "forecasts");
  File<uint8_t> lower(work / "widths");
  File<Literal> one(s.table("literal", "one")),
      three(s.table("literal", "three"));
  File<Id> pages(s.target() / "pages"), overlap(s.table("overlap", "rows")),
      present(s.table("overlap", "six"));
  require(one.size() == target.tokens() && three.size() == one.size() &&
              lower.size() == one.size() && present.size() == one.size() &&
              pages.size() == target.rows() &&
              overlap.size() == 2 * pages.size(),
          "Incompatible positions");
  Results columns(s, train.words.view(), work, first_ref, false, first);
  Results sixes(s, train.words.view(), work, six_ref, true, whole);
  size_t at = 0;
  for (Id r = 0; r < target.rows(); ++r) {
    bool clear = !overlap[r * 2] && !overlap[r * 2 + 1];
    auto line = target.row(r);
    for (Id cut = 1; cut <= line.size(); ++cut) {
      Id i = target.starts[r] + cut - r - 3;
      auto trial = (at < replies.size() && replies[at].request == i)
                       ? &replies[at++]
                       : nullptr;
      if (trial && trial->lower != lower[i])
        throw std::runtime_error("Different search width");
      Check c{pages[r], r, cut,
              after(target.words.view(), target.starts[r] + cut - 1),
              line.size() - cut >= 6};
      bool fresh = cut >= 5 && c.truth[0] && one[i + 1].width < 6;
      for (auto *measure : {&columns, &sixes})
        measure->observe(i, c, one[i], three[i], trial, clear, !present[i],
                         fresh, lower[i]);
    }
  }
  require(at == replies.size(), "Unassigned replies");
  Panel::header(std::cout);
  columns.finish();
  sixes.finish();
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 8,
          "Expected base split study first_ref six_ref first_rule whole_rule");
  run({argv[1], argv[2]}, argv[3], argv[4], argv[5], lookup(argv[6]),
      lookup(argv[7]));
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
