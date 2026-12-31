// Replay the selected and rival Masses for every opening in increasing
// request order. Validate every disagreement before considering the sample.
#include "../../../../combined/prior.hpp"
#include <iostream>
namespace {
using namespace combined;
struct Overrides {
  File<Written> changes;
  Id i = 0;
  explicit Overrides(const Path &file) : changes(file) {}
  Id get(Id rid, Id fallback) {
    if (i < changes.size() && changes[i].number == rid)
      return changes[i++].proposal[0];
    return fallback;
  }
  void check() const { require(i == changes.size(), "Unused overrides"); }
};
struct Disagreements {
  File<std::array<Id, 3>> rows;
  Id i = 0;
  explicit Disagreements(const Path &file) : rows(file) {}
  void check(Id rid, Id a, Id b) {
    if (a == b || !a || !b || a == missing || b == missing)
      return;
    if (rows[i++] != std::array{rid, a, b})
      throw std::runtime_error("Inconsistent disagreement");
  }
  void end() const { require(i == rows.size(), "Unused disagreements"); }
};
void compare(const Path &base, std::string split, const Path &work,
             bool pilot) {
  Source source{base, split};
  Text data(source.target());
  File<Prior> prior(source.table("combined", "prior"));
  require(prior.size() == data.tokens(), "Missing column replies");
  auto literal = source.table("literal", pilot ? "short_next" : "strong_next");
  auto article =
      pilot ? base.parent_path() / "history" / "pilot" / (split + ".change")
            : source.table("history", "change");
  Overrides given(source.table("combined", "next")), strong(literal),
      history(article);
  Disagreements a(work / "vs_strong"), b(work / "vs_history");
  Id rid = 0;
  for (Id r = 0; r < data.rows(); ++r) {
    auto row = data.row(r);
    for (Id j = 0; j < row.size(); ++j, ++rid) {
      auto one = prior[rid].column[0];
      auto x = given.get(rid, one);
      auto y = strong.get(rid, one);
      auto z = history.get(rid, one);
      if (j >= 4) {
        a.check(rid, x, y);
        b.check(rid, x, z);
      }
    }
  }
  require(rid == prior.size(), "Wrong number of openings");
  given.check();
  strong.check();
  history.check();
  a.end();
  b.end();
  std::cout << "replayed " << rid << " disagreements " << a.i << " " << b.i
            << std::endl;
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 5, "Usage: candidates ROOT SPLIT DIR MODE");
  compare(argv[1], argv[2], argv[3], std::string(argv[4]) == "pilot");
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
