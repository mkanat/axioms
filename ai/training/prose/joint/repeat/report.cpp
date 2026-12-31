// Read the generated words and author answers only after all subsequent
// alignment ballots have been published.
#include "../gap/score.hpp"
#include "../recur/record.hpp"
#include "collect.hpp"
#include <iostream>
#include <map>

namespace {
using namespace linked_positions;
using gap_scoring::Name;
using gap_scoring::Panel;
struct Opening {
  Id page;
  bool clear, available, enough, earlier;
  Reply gold, first;
};
struct Values {
  Reply one, last, joint, all, other;
  Values(Span text, const Record &r, bool whole) {
    auto read = [&](const gap::Decision &d) {
      return after(text, whole ? d.whole : d.column);
    };
    one = r.literal.answer(text, !whole);
    last = r.final.empty() ? one : read(r.final);
    auto &a = r.aligned.candidates;
    joint = read(a[bound]);
    all = read(a[any]);
    other = read(a[different]);
  }
};

struct Series {
  Id last_page = missing, n = 0, available = 0, sixes = 0, earlier = 0,
     assigned = 0;
  std::map<std::tuple<Name, Name, Name>, Panel> data;

  void add(Name scope, Name control, Name horizon_name, const Opening &o,
           Reply baseline, Reply trial, Id length) {
    auto same = [&](const Reply &a, const Reply &b) {
      return std::equal(a.begin(), a.begin() + length, b.begin());
    };
    data[{scope, control, horizon_name}].add(o.page, same(baseline, o.gold),
                                             same(trial, o.gold),
                                             !same(baseline, trial));
  }

  void observe(Span text, const Record &r, const Opening &o,
               const File<uint8_t> &letters) {
    bool linked = r.aligned.length != 0;
    bool first = linked && last_page != o.page;
    if (first)
      last_page = o.page;
    n++;
    assigned += linked;
    available += o.available;
    sixes += o.enough;
    earlier += o.earlier;
    if (!o.available)
      return;
    for (bool whole : {false, true}) {
      Values v(text, r, whole);
      auto count = [&](Name scope, Name base, Reply ref, Reply trial) {
        if (whole) {
          add(scope, base, "through_end", o, ref, trial, horizon);
          if (o.enough)
            add(scope, base, "six", o, ref, trial, horizon);
        } else
          add(scope, base, "one", o, ref, trial, 1);
      };
      count("all", "one", v.one, linked ? v.joint : v.one);
      count("all", "last_free", v.last, linked ? v.joint : v.last);
      if (!linked)
        continue;
      auto paired = [&](Name label) {
        count(label, "one", v.one, v.joint);
        count(label, "last_free", v.last, v.joint);
        count(label, "any", v.all, v.joint);
      };
      paired("linked");
      if (first)
        paired("first_linked");
      if (o.clear)
        paired("clear");
      if (letters[r.x])
        paired("letter");
      if (!r.literal.width)
        paired("unknown");
      if (o.earlier && r.extra)
        paired("correct_prompt");
      if (r.extra && !o.earlier)
        paired("changed_prompt");
      if (r.aligned.pages && r.aligned.varied)
        paired("different_y_pages");
      if (r.aligned.repeats > 2)
        paired("more_than_two");
      if (letters[o.gold[0]])
        paired("author_letter");
      if (!r.aligned.candidates[different].empty()) {
        count("extra_witnesses", "any", v.all, v.joint);
        count("extra_witnesses", "different", v.other, v.joint);
      }
      if (whole && r.extra && r.extra < horizon) {
        Reply left{};
        std::copy(o.first.begin() + r.extra, o.first.end(), left.begin());
        auto run = [&](Name scope) {
          add(scope, "retained", "remaining", o, left, v.joint,
              horizon - r.extra);
        };
        run("linked");
        run(o.earlier ? "correct_prompt" : "changed_prompt");
      }
    }
  }

  void show(Name population) {
    std::cerr << population << '\t' << n << '\t' << assigned << '\t'
              << available << '\t' << sixes << '\t' << earlier << '\n';
    for (auto &[id, p] : data) {
      auto [scope, reference, question] = id;
      p.close();
      require(p.before + p.gain == p.after + p.loss &&
                  p.changed >= p.gain + p.loss && p.n >= p.changed &&
                  p.pages >= p.ahead + p.behind,
              "Inconsistent counts");
      std::cout << population << '\t' << scope << '\t' << reference << '\t'
                << question << '\t' << p.n << '\t' << p.pages << '\t'
                << p.changed << '\t' << p.before << '\t' << p.after << '\t'
                << p.gain << '\t' << p.loss << '\t' << p.ahead << '\t'
                << p.behind << '\t' << p.high << '\t' << p.low << '\n';
    }
  }
};

void run(Source s, const Path &origins, const Path &ledger) {
  Text target(s.target());
  File<Id> words(s.index() / "text"), pages(s.target() / "pages"),
      screen(s.table("overlap", "rows"));
  File<uint8_t> letters(s.target() / "letters");
  File<reapply::Transcript> earlier(origins);
  File<Record> proposals(ledger);
  std::array<Series, 3> panels;
  Id row = 0, at = 0;
  for (auto &r : proposals.view()) {
    Id i = r.number;
    while (target.starts[row + 1] - (row + 1) - 2 <= i)
      ++row;
    Id p = i + row + 2, left = target.starts[row + 1] - p - 2;
    Opening o{pages[row],
              !screen[2 * row] && !screen[2 * row + 1],
              r.extra <= left,
              r.extra + horizon <= left,
              true,
              {},
              {}};
    if (r.extra) {
      while (at < earlier.size() && earlier[at].number < i)
        ++at;
      auto &original = earlier[at];
      require(original.number == i && (original.groups & 2) &&
                  original.x == r.x,
              "Unmatched early transfer");
      o.first = original.direct[reapply::move_whole];
      o.earlier =
          o.available && std::equal(o.first.begin(), o.first.begin() + r.extra,
                                    target.words.view().begin() + p + 1);
    }
    if (o.available)
      o.gold = after(target.words.view(), p + r.extra);
    for (Id group = 0; group < panels.size(); ++group)
      if ((r.groups >> group) & 1)
        panels[group].observe(words.view(), r, o, letters);
  }
  std::cerr << "population\tn\tassigned\tavailable\tsixes\tprior_correct\n";
  std::cout
      << "population\tgroup\tbase\thorizon\tn\tpages\tchanged\tbefore\tafter"
         "\tgain\tloss\tup\tdown\tmax\tmin\n";
  for (Id k = 0; k < panels.size(); ++k)
    panels[k].show(std::array{"sample", "unknown", "generated"}[k]);
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 5, "Expected base split original ledger");
  run({argv[1], argv[2]}, argv[3], argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
