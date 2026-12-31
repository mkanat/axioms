// Independent edge cases for the Mass, position and feedback rules.
#include "compose.hpp"
#include "seen.hpp"
using namespace prose_pair;

namespace {
void geometry() {
  auto a = Words{4, 5, 4, 6, 4, 7};
  auto p = Words{4, 5, 4};
  auto o = align(a, p);
  check(o.exact(p) && o.a == 3 && o.b == 3, "Failed repeated alignment");
  p.push_back(90);
  o.extend(a, p);
  check(o.a == 3 && o.b == 3 && o.width == 3 && o.state(p) == 3 &&
            o.advance(a, p) == 4,
        "Stale origin");
  p.push_back(4);
  o.extend(a, p);
  check(o.a == 5 && o.b == 5 && o.width == 1 && o.state(p) == 2,
        "Did not regain position");
  auto t = Words{4, 9, 4, 5};
  auto g = align(a, t);
  check(g.a == 2 && g.width == 2,
        "Longest agreement must beat distance to origin");
  check(project(role + 1, a, o) == end && project(role + 2, a, o) == pass,
        "Bad boundary");
  check(position(a, Words{6, 4}, 0, 0) == role + 3,
        "Need two matches for a skip");
  check(position(a, Words{6, 5}, 0, 0) == 6,
        "A single distant match was marked");
  check(position(a, Words{7}, 0, 0) == role + 5,
        "End should support a movement");
}
void suggestions() {
  Alphabet abc;
  Books pages;
  for (auto [a, b] : {std::pair{"a pick red", "a seem red"},
                      std::pair{"a pick blue", "a want blue"},
                      std::pair{"a choose blue", "a seem blue"},
                      std::pair{"a choose red", "a want red"}})
    pages.push_back({abc.read(a), abc.read(b)});
  Literal literal(pages);
  auto p = abc.read("a");
  auto e = literal.ask(p, abc.id("want"));
  check(e.width == 2 && e.top.value == abc.id("seem") && e.top.n == 2 &&
            e.top.total == 4 && e.attested,
        "Start and plurality ties");
  check(!literal.ask(p, abc.id("new")).attested, "False license");
  check(literal.ask(abc.read("unknown"), end).top.value == pass,
        "Unseen position");
  auto known = literal.ask(abc.read("a want red"), end);
  check(known.attested && known.top.value == end && known.width == 4,
        "End at full match");
  Search spans(pages);
  check(spans.includes(abc.read("pick blue")) &&
            spans.includes(abc.read("seem red")),
        "Missing training span");
  check(!spans.includes(abc.read("red a")) &&
            !spans.includes(abc.read("seem red a")),
        "Cross-row match");
}

void projection() {
  Alphabet abc;
  Books pages;
  auto add = [&](std::string a, std::string b) {
    pages.push_back({abc.read(a), abc.read(b)});
  };
  add("a ( red ) east .", "a east .");
  add("a ( blue ) west .", "a west .");
  add("a ( purple ) up .", "a up .");
  add("a ( silver blue ) west .", "a west .");
  Writer writer(pages, abc, "-", {license_near, concur});
  auto row = abc.read("a ( other ) north ."), p = abc.read("a");
  auto o = align(row, p);
  auto thought = writer.think(row, p, o);
  auto e = writer.answer(row, p, thought);
  check(e[copy] == abc.id("(") && e[base] == abc.id("(") &&
            e[paired] == abc.id("north"),
        "Did not transfer the position");
  check(e[concur_literal] == abc.id("west") &&
            e[concur_donor] == abc.id("east"),
        "Wrong literal or earliest donor");
  check(e[concur_stay] == abc.id("(") && e[concur_swap] == abc.id("north") &&
            e[concur_one] == abc.id("("),
        "Not at same handover");
  auto result = Composer(writer, row).expand(p, o, e, thought, true, true);
  check(result[paired][0] == abc.id("north") &&
            result[paired][1] == abc.id(".") && result[paired][2] == end &&
            result[paired][3] == pass,
        "End and padding");
  check(result[copy][0] == abc.id("(") && result[copy][3] == abc.id("north"),
        "Copy does not move");
  auto longer = abc.read("a ( one two three ) sea .");
  auto trial = writer.think(longer, p, o);
  auto landing = trial.skip.two;
  check(landing.ok() && landing.evidence->yes == 4 &&
            landing.evidence->seen == 4 && landing.evidence->widths.size() == 2,
        "Width evidence");
  check(landing.at_word(longer) == abc.id("sea") &&
            landing.evidence->novel(abc.id("sea")) &&
            landing.modal(longer, o) == abc.id("three"),
        "Use of fresh width");
}

void merge_votes() {
  Alphabet abc;
  Books observations;
  for (auto [a, b] : {std::pair{"a ( red ) east .", "a east ."},
                      std::pair{"a ( blue blue ) west .", "a west ."},
                      std::pair{"a ( pink red red ) up .", "a up ."}})
    observations.push_back({abc.read(a), abc.read(b)});
  auto p = abc.read("a"), a = abc.read("a ( green yellow north north north .");
  auto o = align(a, p);
  for (int n : {1, 12}) {
    Books evidence;
    for (int i = 0; i < n; ++i)
      evidence.insert(evidence.end(), observations.begin(), observations.end());
    Bridge marked(evidence);
    auto x = marked.ask(a, p, o);
    check(!x.three.marked.majority() && x.merged == abc.id("north"),
          "Failed to merge projections");
    auto short_a = abc.read("a ( green yellow");
    check(marked.ask(short_a, p, o).merged == pass,
          "Votes beyond End left the denominator");
    auto other = abc.read("a ( green yellow south south south .");
    check(marked.ask(other, p, o).merged == abc.id("south"),
          "Cached the old projected word");
  }
}
} // namespace
int main() {
  geometry();
  suggestions();
  projection();
  merge_votes();
}
