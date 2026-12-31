// Use earlier ballots only as fallbacks. Each override is defined by
// training support in intervals, independently of the article outcome.
#include "interval.hpp"
#include "../gap/score.hpp"
#include <iostream>
#include <map>

namespace {
using namespace spacing;
using gap_scoring::Name;
using gap_scoring::Panel;

struct Previous {
  File<Written> items;
  Id n = 0;
  explicit Previous(const Path &p) : items(p) {}
  Reply answer(Id i, Reply old) {
    while (n < items.size() && items[n].number < i)
      ++n;
    return n < items.size() && items[n].number == i ? items[n].proposal : old;
  }
};
struct Scores {
  bool whole;
  Span text;
  Previous literal, joint;
  std::map<std::array<Name, 3>, Panel> table;
  std::array<Id, 3> previous{missing, missing, missing};
  Scores(bool w, Span words, Source s, const Path &work, bool pilot)
      : whole(w), text(words),
        literal(pilot ? work / "empty"
                      : s.table("literal", w ? "strong_six" : "strong_next")),
        joint(work / (s.split + (w ? ".six" : ".next"))) {}

  void observe(const Record &v, const Transfer *record, const Literal &one,
               const File<uint8_t> &letters, Id page, Id cut, bool clear,
               Reply truth) {
    auto simple = one.answer(text, !whole);
    auto before = joint.answer(v.number, literal.answer(v.number, simple));
    bool eligible = !whole || truth.back();
    auto same = [&](Reply a, Reply b) {
      return whole ? a == b : a.front() == b.front();
    };
    auto add = [&](Name decision, Name group, Name base, Reply old,
                   Reply trial) {
      table[{decision, group, base}].add(page, same(old, truth),
                                         same(trial, truth), !same(old, trial));
    };
    auto &shifted = v.choices[shift];
    auto &ballot = record ? record->offer[whole] : empty;
    bool strict = record && (whole ? record->whole : record->first);
    if (record)
      require(record->number == v.number && record->fixed == shifted.depth() &&
                  record->common == v.choices[replace].depth() &&
                  strict == bool(approve(v, one, shift, whole)) &&
                  ballot.p == (whole ? shifted.whole : shifted.column),
              "Filed interval differs");
    auto proposed = record ? after(text, ballot.p) : before;
    std::array active{record != nullptr,
                      strict && record->fixed > record->prior(),
                      strict && record->fixed == record->prior()};
    for (Id j = 0; j < active.size(); ++j) {
      Name focus = std::array{"raw", "higher", "equal"}[j];
      bool changes = active[j] && !same(proposed, before);
      bool first = changes && previous[j] != page;
      if (first)
        previous[j] = page;
      if (!eligible)
        continue;
      add(focus, "all", "joint", before, active[j] ? proposed : before);
      if (!active[j])
        continue;
      add(focus, "issued", "one", simple, proposed);
      auto pair = [&](Name key, bool test = true) {
        if (test)
          add(focus, key, "joint", before, proposed);
      };
      bool known = ballot.flags & together;
      bool apart = ballot.flags & separate;
      bool reverse = ballot.flags & reversed;
      bool twice = ballot.flags & repeated;
      bool full = letters[ballot.a] && letters[ballot.b] && letters[ballot.x];
      pair("issued");
      pair("changed", changes);
      pair("first", first);
      pair("clear", clear);
      pair("spaced", whole && cut % horizon == 1);
      pair("author_letters",
           std::ranges::all_of(Span(truth).first(whole ? horizon : 1),
                               [&](Id x) { return letters[x] != 0; }));
      pair("ambiguous", ballot.flags & ambiguous);
      pair("letters", full);
      pair("short", ballot.flags & short_form);
      pair("long", ballot.flags & long_form);
      pair("both", known);
      pair("without", !known);
      pair("repeated", twice);
      pair("separate", apart);
      pair("reversed", reverse);
      pair("separate_without_both", apart && !known);
      pair("both_without_separate", known && !apart);
      pair("both_and_separate", known && apart);
      pair("reversed_without_both", reverse && !known);
      pair("both_without_reversed", known && !reverse);
      pair("both_and_reversed", known && reverse);
      if (full)
        pair(known ? "letters_both" : "letters_without");
      if (ballot.way == prompt_longer) {
        pair("prompt");
        pair(known ? "prompt_both" : "prompt_without");
      } else {
        pair("source");
        pair(known ? "source_both" : "source_without");
      }
    }
  }
  void print(std::ostream &out) {
    for (auto &[labels, p] : table) {
      p.close();
      require(p.before + p.gain == p.after + p.loss && p.n >= p.changed &&
                  p.changed >= p.gain + p.loss && p.pages >= p.ahead + p.behind,
              "Bad paired intervals");
      out << (whole ? 6 : 1);
      for (auto id : labels)
        out << '\t' << id;
      out << '\t' << p.n << '\t' << p.pages << '\t' << p.changed << '\t'
          << p.before << '\t' << p.after << '\t' << p.gain << '\t' << p.loss
          << '\t' << p.ahead << '\t' << p.behind << '\t' << p.high << '\t'
          << p.low << '\n';
    }
  }
  static constexpr Answer empty{};
};

void run(Source s, bool pilot, const Path &work, const Path &folder,
         const Path &out) {
  Text target(s.target());
  File<Id> text(s.index() / "text"), pages(s.target() / "pages"),
      screen(s.table("overlap", "rows"));
  File<uint8_t> letters(s.target() / "letters");
  File<Literal> one(s.table("literal", "one"));
  File<Record> rows(folder / "rows");
  File<Transfer> transferred(folder / "intervals");
  Scores next(false, text.view(), s, work, pilot),
      six(true, text.view(), s, work, pilot);
  Id row = 0, at = 0;
  for (auto &v : rows.view()) {
    auto i = v.number;
    while (target.starts[row + 1] - (row + 1) - 2 <= i)
      ++row;
    Id p = i + row + 2, cut = p + 1 - target.starts[row];
    auto *current = v.choices[shift].n ? &transferred[at++] : nullptr;
    bool clear = !screen[2 * row] && !screen[2 * row + 1];
    for (auto *test : {&next, &six})
      test->observe(v, current, one[i], letters, pages[row], cut, clear,
                    after(target.words.view(), p));
  }
  require(at == transferred.size(), "Unused intervals");
  std::ofstream output(out / "extension.tsv");
  output.exceptions(std::ios::badbit | std::ios::failbit);
  output << "horizon\tdecision\tgroup\tbase\tn\tpages\tchanged\tbefore"
            "\tafter\tgain\tloss\tup\tdown\tlargest\tsmallest\n";
  next.print(output);
  six.print(output);
  output.close();
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 7, "Expected base split pilot work source output");
  run({argv[1], argv[2]}, bool(std::stoul(argv[3])), argv[4], argv[5], argv[6]);
} catch (std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
