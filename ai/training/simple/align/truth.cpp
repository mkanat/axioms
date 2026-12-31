// Only the scoring pass may read the private map of expected page pairs.
// Recover how each linked counterpart would score, even when a tie was lost.
#include "align.hpp"

namespace {
using namespace articles;
void recover(const Path &dir, const std::vector<Id> &answers, bool hidden) {
  Rows ordinary(dir / "public" / "en", hidden),
      simple(dir / "public" / "simple", hidden);
  require(answers.size() == simple.size(), "Bad answer order");
  Origins origins(ordinary, simple);
  std::vector<Features> count(ordinary.size());
  std::vector<Id> pos(1 + std::max(ordinary.vocabulary, simple.vocabulary),
                      none),
      touched;
  std::ofstream stream(dir / "key" /
                           (hidden ? "hidden.truth" : "visible.truth"),
                       std::ios::binary);
  stream.exceptions(std::ios::badbit | std::ios::failbit);
  for (Id j = 0; j < simple.size(); ++j) {
    Id expected = answers[j];
    require(expected < ordinary.size(), "Missing ordinary entry");
    const auto &row = simple[j];
    for (auto x : row.first)
      pos[x.value & form] = x.at;
    touched.clear();
    origins.collect(j, count, [&](Id i) { touched.push_back(i); });
    Displacements d(ordinary[expected], row, pos);
    auto &x = count[expected];
    auto scores = x.origins() ? d.rank(x) : Scores{};
    stream.write(reinterpret_cast<const char *>(scores.data()),
                 scores.size() * 4);
    for (auto i : touched)
      count[i] = {};
    for (auto x : row.first)
      pos[x.value & form] = none;
  }
  stream.close();
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 2, "Expected partition folder");
  Path dir(argv[1]);
  for (auto mode : {"hidden", "visible"})
    require(
        std::filesystem::exists(dir / "out" / (std::string(mode) + ".sha256")),
        "Predictions not sealed");
  std::ifstream f(dir / "key" / "answers");
  std::vector<Id> answers;
  Id j;
  while (f >> j)
    answers.push_back(j);
  require(f.eof() && !answers.empty(), "Malformed answer file");
  for (bool hidden : {false, true})
    recover(dir, answers, hidden);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
