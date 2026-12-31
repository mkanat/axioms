// Issue every interval comparison. Only training placements and the
// precommitted ordinary answers and hypothetical questions are read.
#include "placements.hpp"
#include <iostream>

namespace {
using namespace vary;
void run(const Path &prior, const Path &source, const Path &dest) {
  File<Trial> trials(prior / "trials");
  File<Id> keys(prior / "questions");
  File<Placement> sites(source);
  Training training(sites.view());
  Span questions = keys.view();
  Binary out(dest);
  size_t count = 0, total = 0;
  for (auto &t : trials.view()) {
    auto gap = take_questions(questions, t);
    if (t.overlap)
      continue;
    auto &fixed = training.get(t);
    total += fixed.at.size();
    out.add(vary::decide(t, fixed, gap));
    ++count;
  }
  require(questions.empty(), "Extra hypothetical spans");
  out.close();
  std::cout << count << " openings, " << total
            << " training placements at the same displacement\n";
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 4, "Expected ordinary files, training placements and output");
  run(argv[1], argv[2], argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
