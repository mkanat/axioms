// Use only the physically present earlier G, the supplied intervening
// positions and the placements of its beginning in training.
#include "construct.hpp"
#include <iostream>
namespace {
using namespace movement;
void run(const Path &folder, const Path &data, const Path &dest) {
  File<Trial> trials(folder / "trials");
  File<Id> keys(folder / "questions");
  File<Placement> table(data);
  std::unordered_map<Reply, Occurrences, Hash> index;
  for (auto &x : table.view())
    collect(x, index[x.g]);
  Span words = keys.view();
  Binary out(dest);
  size_t n = 0, questions = 0;
  const Occurrences empty;
  for (auto &t : trials.view()) {
    auto gap = take_questions(words, t);
    if (t.overlap)
      continue;
    auto where = index.find(t.g);
    auto &choices = where == index.end() ? empty : where->second;
    auto result = construct(t, gap, choices);
    n += !!result.entries[Both].pages;
    ++questions;
    out.add(result);
  }
  require(words.empty(), "Extra questions");
  out.close();
  std::cout << questions << " openings, " << n << " allow a transfer\n";
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 4, "Expected questions, training placements and output");
  run(argv[1], argv[2], argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
