#include "motion.hpp"

namespace {
using namespace signed_position;
void signed_words() {
  auto source = Words{2, 3, 4, 3, 5, 7, 4, 8};
  auto mark = [&](Words answer) {
    return measure(source, answer, 4, 0).generate(answer.front());
  };
  auto pair = mark({4, 3});
  check(pair[ordinary] == 4 && pair[back] == zero - 2 && pair[single] == 4 &&
            pair[expand] == zero - 2,
        "Backward two-position match");
  check(pair[nearest] == zero + 2, "Nearest tie must prefer forward");
  auto lone = mark({2, 5});
  check(lone[ordinary] == 2 && lone[back] == 2 &&
            lone[single_back] == zero - 4 && lone[single_plus] == 2 &&
            lone[expand] == zero - 4,
        "Single unique earlier word");
  auto next = mark({4, 8});
  for (auto x : next)
    check(x == zero + 2, "Ordinary placement");
  auto here = mark({5, 7});
  for (auto x : here)
    check(x == zero, "Current source word");
  auto after = mark({7, 2});
  check(after[ordinary] == 7 && after[single_back] == 7 &&
            after[single_plus] == zero + 1,
        "Single later word");
  check(apply(zero - 4, source, 4) == 2 && apply(zero + 4, source, 4) == end &&
            apply(zero + 5, source, 4) == pass &&
            apply(zero - 5, source, 4) == pass,
        "Invalid displacement");
  Words range(160, 3);
  range[0] = 5;
  auto t = Words{5, 3};
  check(measure(range, t, 64, 0).generate(5)[back] == zero - 64,
        "Maximum negative offset");
  check(measure(range, t, 65, 0).generate(5)[expand] == 5, "Out of range");
}
void recover() {
  Alphabet abc;
  Books books;
  for (auto s : {"north", "west", "south", "east"}) {
    std::string word = s;
    books.push_back({abc.read(word + " is here today ."),
                     abc.read("here " + word + " is .")});
  }
  Engine writer(books);
  auto source = abc.read("new is here today .");
  auto p = abc.read("here");
  auto answer = writer.answer(source, p, align(source, p));
  check(answer.observed == zero - 3 && answer.reverse == zero - 3 &&
            answer.word[expand] == abc.id("new"),
        "New placement");
  check(answer.word[raw] == abc.id("north") &&
            answer.word[stay] == abc.id("today"),
        "First donor and zero offset");
  check(answer.reflected == pass && answer.word[reflect] == answer.word[base],
        "Invalid reflection");
  for (auto m : {transfer, varied, diffuse, fresh, rich, alone, earlier})
    check(answer.word[m] == abc.id("new"),
          "All contributors distinct and unfamiliar");
  check(answer.word[constant] == answer.word[ordinary] &&
            answer.word[later] == answer.word[ordinary],
        "Variation and orientation controls");
  for (Id i = 1; i < books.size(); ++i)
    books[i] = books.front();
  Engine repeat(books);
  auto test = repeat.answer(source, p, align(source, p));
  check(test.word[constant] == abc.id("new") &&
            test.word[fresh] == abc.id("new") &&
            test.word[diffuse] == test.word[ordinary],
        "Constant contributors");
}
} // namespace
int main() {
  signed_words();
  recover();
}
