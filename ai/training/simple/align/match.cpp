// Read the two unlabelled collections. Every method compares the same
// proposed paragraph pairs. Save the winners in both directions.
#include "align.hpp"

namespace {
using namespace articles;
void compare(Path input, Path output, bool hide) {
  Rows en(input / "en", hide), simple(input / "simple", hide);
  std::string name = hide ? "hidden" : "visible";
  std::cout << name << ' ' << en.size() << " and " << simple.size()
            << " paragraphs\n"
            << std::flush;
  Origins book(en, simple);
  std::cout << book.features << " shared origins, " << book.comparisons
            << " encounters\n"
            << std::flush;
  std::vector<Features> count(en.size());
  std::vector<Id> pos(1 + std::max(en.vocabulary, simple.vocabulary), none),
      touched;
  Result answers(en, simple);
  for (Id j = 0; j < simple.size(); ++j) {
    const auto &row = simple[j];
    for (auto x : row.first)
      pos[x.value & form] = x.at;
    touched.clear();
    book.collect(j, count, [&](Id i) { touched.push_back(i); });
    for (Id i : touched) {
      Displacements d(en[i], row, pos);
      answers.add(d.rank(count[i]), i, j);
      count[i] = {};
    }
    for (auto x : row.first)
      pos[x.value & form] = none;
  }
  answers.save(output, name);
  std::cout << answers.candidates << " proposed English-Simple pairs\n"
            << std::flush;
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 3, "Expected the input and output folders");
  for (bool hide : {false, true})
    compare(argv[1], argv[2], hide);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
