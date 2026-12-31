// Separate the recorded choices from comparison with withheld answers.
#include "../gap/score.hpp"
#include "proof.hpp"
#include <iostream>
#include <map>

namespace {
using namespace placement;
using gap_scoring::Adjustments;
using gap_scoring::Name;
using gap_scoring::Panel;
using gap_scoring::Total;

struct Comparisons {
  bool whole;
  Span words;
  File<Record> proposals;
  File<Proof> proofs;
  File<Written> issued;
  Adjustments stronger, prior, gaps;
  std::array<Total, 4> all{};
  std::array<Panel, 4> primary{};
  static constexpr std::array controls{"literal", "strong", "returns", "gap"};
  Total through;
  Panel full;
  Id p = 0, v = 0, first = missing, different = missing;
  std::map<std::pair<Name, Name>, Panel> panels;

  Comparisons(bool w, Span text, const Path &work, const Path &strong,
              const Path &earlier, const Path &gap)
      : whole(w), words(text), proposals(work / (w ? "whole" : "column")),
        proofs(work / (w ? "whole.proof" : "column.proof")),
        issued(work / (w ? "whole.replies" : "column.replies")),
        stronger(strong), prior(earlier), gaps(gap) {}

  bool same(Reply x, Reply y) const {
    return whole ? x == y : x.front() == y.front();
  }

  void observe(Id i, Id page, const Literal &one, Reply gold, bool six,
               bool clear, bool fresh, const File<uint8_t> &letters) {
    Reply literal = one.answer(words, !whole);
    bool returned =
        prior.at < prior.changes.size() && prior.changes[prior.at].number == i;
    std::array compare{literal, stronger.reuse(i, literal),
                       prior.reuse(i, literal), gaps.reuse(i, literal)};
    bool ready = !whole || six;
    auto right = [&](Reply value) { return same(value, gold); };
    if (ready)
      for (Id j = 0; j < controls.size(); ++j)
        all[j].consider(right(compare[j]));
    if (whole)
      through.consider(right(compare[3]));
    if (p == proposals.size() || proposals[p].number != i) {
      if (ready && returned)
        panels[{"coverage", "returns_only"}].add(page, right(literal),
                                                 right(compare[2]),
                                                 !same(literal, compare[2]));
      return;
    }

    auto &a = proposals[p++];
    Reply proposed = a.transferred(words), raw = after(words, a.raw);
    bool ok = right(proposed), accepted = a.accepted();
    bool first_on_page = accepted && first != page;
    bool first_change = accepted && different != page && !same(proposed, raw);
    if (first_on_page)
      first = page;
    if (first_change)
      different = page;
    const Proof *check = nullptr;
    if (accepted) {
      check = &proofs[v];
      auto &written = issued[v++];
      if (check->number != a.number || written.number != i ||
          written.proposal != proposed)
        throw std::runtime_error("Wrong assignment");
      if (whole)
        full.add(page, right(compare[3]), ok, !same(compare[3], proposed));
    }
    if (!ready)
      return;
    auto take = [&](Name group, Name label, Reply base) {
      panels[{group, label}].add(page, right(base), ok, !same(base, proposed));
    };
    auto evidence = [&](Name label) { take("evidence", label, raw); };
    evidence("all_marked");
    if (a.place.pages())
      evidence("multiple_pages");
    if (a.exact.varied())
      evidence("same_full");
    if (!accepted) {
      if (returned)
        panels[{"coverage", "returns_only"}].add(page, right(literal),
                                                 right(compare[2]),
                                                 !same(literal, compare[2]));
      if (a.place.count == 1)
        evidence("one_witness");
      else if (!a.place.pages())
        evidence("one_page");
      else
        evidence("same_y");
      return;
    }
    for (Id j = 0; j < controls.size(); ++j)
      primary[j].add(page, right(compare[j]), ok, !same(compare[j], proposed));

    auto condition = [&](Name label, bool active) {
      if (active)
        take("transfer", label, raw);
    };
    auto own = after(words, a.site);
    evidence("primary");
    take("matched", "winning_site", own);
    take("matched", "after_vote", a.afterwards(words));
    take("matched", "earlier", replace(own, a.mask, a.earlier));
    if (a.earlier != a.x)
      take("matched", "earlier_distinct", replace(own, a.mask, a.earlier));
    if (a.other) {
      auto control = replace(own, a.mask, a.other);
      take("matched", "nearest_count", control);
      if (a.alternative == a.frequency)
        take("matched", "equal_count", control);
    }

    if (!returned)
      take("coverage", "only_here", compare[1]);
    else if (same(compare[2], proposed))
      take("coverage", "same_return", compare[1]);
    else
      take("coverage", "different_return", compare[2]);

    condition("first_accepted", first_on_page);
    condition("first_change", first_change);
    condition("clear", clear);
    condition("author_new_six", fresh);
    condition("proposal_new_six", !check->six);
    condition("both_new_six", !check->six && fresh);
    condition("real_six", six);
    condition("alphabetic_x", letters[a.x]);
    condition("alphabetic_xy", letters[a.x] && letters[a.y]);
    bool real_words =
        whole ? std::ranges::all_of(gold, [&](Id x) { return letters[x]; })
              : bool(letters[gold.front()]);
    condition("alphabetic_answer", real_words);
    condition("alphabetic_xy_answer",
              real_words && letters[a.x] && letters[a.y]);
    condition("known_x", a.frequency);
    condition("unknown_x", !a.frequency);
    condition("tie", a.tied);
    condition("untied", !a.tied);
    condition("repeated_position", std::popcount(a.mask) > 1);
    condition("gap_before", a.d == one.width + 1);
    condition("gap_within", a.d <= one.width);
    condition("first_marked", a.mask & 1);
    condition("later_only", !(a.mask & 1));
    bool novel = check->unseen(a);
    condition("new_distance", novel);
    condition("new_distance_known", novel && a.frequency);
    condition("new_distance_letters",
              novel && a.frequency && letters[a.x] && letters[a.y]);
    condition("seen_distance", !novel);
    condition("new_first_distance", (a.mask & 1) && !check->repeated.front());
  }

  void finish() {
    require(p == proposals.size() && v == proofs.size() && v == issued.size(),
            "Extra assignments");
    stronger.done();
    prior.done();
    gaps.done();
    if (whole)
      full.show(std::cout, true, "through_end", "gap", through);
    for (Id j = 0; j < controls.size(); ++j)
      primary[j].show(std::cout, whole, "fallback", controls[j], all[j]);
    for (auto &[id, a] : panels)
      a.show(std::cout, whole, id.first, id.second, {a.n, a.before});
  }
};

void run(Source s, const Path &work, const Path &gap, const Path &fallback) {
  File<Id> source(s.index() / "text");
  Text target(s.target());
  File<Id> pages(s.target() / "pages"), overlap(s.table("overlap", "rows")),
      present(s.table("overlap", "six"));
  File<Literal> one(s.table("literal", "one"));
  File<uint8_t> alphabet(s.target() / "letters");
  require(one.size() == target.tokens() && pages.size() == target.rows() &&
              present.size() == target.tokens() &&
              overlap.size() == 2 * target.rows(),
          "Inconsistent positions");
  auto ref = [&](const char *part, const char *name) {
    return fallback.empty() ? s.table(part, name) : fallback;
  };
  Comparisons column(false, source.view(), work, ref("literal", "strong_next"),
                     ref("returns/support", "column.replies"),
                     gap / "firm.column");
  Comparisons whole(true, source.view(), work, ref("literal", "strong_six"),
                    ref("returns/support", "whole.replies"),
                    gap / "main.whole");
  for (Id row = 0; row < target.rows(); ++row) {
    auto line = target.row(row);
    bool clear = !overlap[2 * row] && !overlap[2 * row + 1];
    for (Id cut = 1; cut <= line.size(); ++cut) {
      Id pos = target.starts[row] + cut - 1;
      Id i = pos - row - 2;
      auto answer = after(target.words.view(), pos);
      bool enough = line.size() - cut >= horizon;
      for (auto *view : {&column, &whole})
        view->observe(i, pages[row], one[i], answer, enough, clear, !present[i],
                      alphabet);
    }
  }
  Panel::header(std::cout);
  column.finish();
  whole.finish();
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 5 || argc == 6,
          "Expected base split work gap [empty_pilot_controls]");
  run({argv[1], argv[2]}, argv[3], argv[4], argc == 6 ? argv[5] : "");
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
