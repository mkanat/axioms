// Look for the writer's own full six anywhere in training. The separate
// overlap ledger refers to the author's text, which can give a different
// answer.
#include "../../overlap/lookup.hpp"
#include "proposal.hpp"
#include <iostream>
#include <map>

using namespace shorter;
int main(int argc, char **argv) try {
  require(argc == 4, "Expected base, additions and output");
  Source s{argv[1], "train"};
  Text t(s.index());
  File<Id> counts(s.index() / "counts"), positions(s.index() / "positions");
  joint::Lookup find(t.words.view(), counts.view(), positions.view());
  File<Addition> a(argv[2]);
  Binary out(argv[3]);
  std::map<Reply, Id> seen;
  Id fewer = 0, fresh = 0;
  for (auto &r : a.view()) {
    auto [at, newly] = seen.try_emplace(r.proposal, 0);
    if (newly) {
      if (!r.proposal.back())
        at->second = missing;
      else
        find.each(r.proposal, [&](Id p) {
          at->second = p;
          return false;
        });
    }
    fewer += at->second == missing;
    fresh += !at->second;
    out.add(Exposure{r.d.number, at->second});
  }
  out.close();
  std::cout << a.size() << " proposals, " << seen.size() << " distinct, "
            << fewer << " shorter than six, " << fresh << " fresh sixes\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
