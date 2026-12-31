#include "rules.hpp"
using namespace recurrent;
namespace {
void lengths() {
  Matrix matrix;
  matrix.add(Words{2, 3, 4, 2, 3});
  matrix.finish();
  auto a = Words{2, 3, 9, 2};
  auto present = matrix.ask({}, a, 3);
  check(present.d == 3 && present.exact && present.repeated && present.single &&
            !present.in_source,
        "Pair movement");
  auto b = Words{2, 3, 9, 9, 2};
  auto longer = matrix.ask(Words{2, 3}, b, 3);
  check(longer.d == 4 && !longer.exact && longer.repeated && !longer.single &&
            longer.in_source,
        "Different distance");
  auto from_source = matrix.ask(Words{2, 3, 7, 8, 2, 3}, b, 3);
  check(from_source.exact && from_source.single && from_source.in_source,
        "Source distance");
  auto individual = matrix.ask({}, Words{8, 3, 4, 8}, 3);
  check(!individual.exact && individual.single, "Individual Mass only");
  auto overlap = matrix.ask(Words{3, 3, 3}, Words{3, 3, 3}, 3);
  check(overlap.d == 1 && overlap.exact, "Overlapping Collection");
  check(!matrix.ask({}, Words{8, 3, 4, 2}, 3).d, "Different preceding word");
}
void first_use() {
  Books data{{{5}, {7, 2, 3, 3}}, {{8}, {7, 2, 3}}, {{2}, {7, 2, 3}},
             {{9}, {4, 2, 3}},    {{3}, {7, 2, 3}}, {{8}, {3, 7, 2, 3}}};
  Introductions sample(data);
  auto n = sample.ask(Words{4}, Words{7, 2}, 3, 2);
  check(n.required && n.long_count == 3 && n.short_count == 4,
        "Count distinct new insertions");
  check(!sample.ask(Words{3}, Words{7, 2}, 3, 2).required, "Source occurrence");
  check(!sample.ask({}, Words{3, 7, 2}, 3, 2).required, "Prompt occurrence");
  check(!sample.ask({}, Words{7, 2}, end, 2).required, "End is separate");
  check(sample.ask({}, Words{40}, 3, 0).short_count == 0, "No matching suffix");
}
void placements() {
  auto a = Words{2, 3, 5, 8, 9};
  auto p = Words{2, 3, 4, 2};
  auto r = previous(a, p);
  check(r.proposed == 3 && r.d == 3, "Known completion");
  check(previous(a, Words{2, 3, 2, 8, 2}).proposed == 8, "Nearest occurrence");
  Returns counters;
  for (Id i = 0; i < 3; ++i)
    counters.add(i, a, Words{2, 3, 4, 2, 3, 5, 2, 9});
  check(counters.accepted(r, 3) && counters.accepted(r, 0) &&
            !counters.accepted(r, 2),
        "Include displacement");
  check(counters.groups.at(key(r.form, 3)).n == 3, "Count once per article");
  for (Id i = 3; i < 6; ++i)
    counters.add(i, a, Words{2, 3, 4, 2, 9});
  check(!counters.accepted(r, 3), "Ties leave the original choice");
}
void insertion() {
  for (Id n : {1u, 3u}) {
    Alphabet words;
    Pair example{words.read("source ."), words.read("x code .")};
    Books data(n, example);
    Engine job(data, words);
    auto p = words.read("x");
    auto state = job.ask(example.source, p, align(example.source, p));
    check(state.words[chosen] == words.id("code"), "Expected target word");
    check(state.words[insert] == words.id(n == 3 ? "code" : "."),
          "Insert with three articles");
    check(state.words[never] == words.id("."), "No unobserved insertions");
  }
}
} // namespace
int main() {
  lengths();
  first_use();
  placements();
  insertion();
}
