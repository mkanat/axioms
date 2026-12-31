// No answers or article screens enter this pass. A sampled article
// contributes every nonempty opening, including the last before End.
#include "search.hpp"
#include <iostream>

namespace {
using namespace spacing;
void run(Source s, bool pilot, const Path &out) {
  File<Id> text(s.index() / "text"), offsets(s.index() / "counts"),
      sites(s.index() / "positions"), pages(s.target() / "pages");
  File<Literal> one(s.table("literal", "one"));
  Text held(s.target());
  require(one.size() == held.tokens() && pages.size() == held.rows(),
          "Inconsistent inputs");
  Search search(text.view());
  gap::Access lookup(text.view(), offsets.view(), sites.view());
  Binary rows(out / "rows"), witnesses(out / "sites");
  uint64_t n = 0, searched = 0, visits = 0, observations = 0;
  for (Id r = 0; r < held.rows(); ++r) {
    if (!pilot && !sample(pages[r]))
      continue;
    gap::Recent recent;
    auto line = held.row(r);
    for (Id cut = 1; cut <= line.size(); ++cut) {
      Id i = held.starts[r] + cut - r - 3;
      auto prompt = line.first(cut);
      recent.add(lookup.ending(prompt));
      auto v = search.issue(i, prompt, one[i].width, recent);
      rows.add(v);
      for (auto k : {replace, prompt_longer, source_longer})
        for (auto a : search.sites(k))
          witnesses.add(a);
      ++n;
      searched += v.minimum != 0;
      visits += v.visits;
      observations += v.observations;
    }
  }
  rows.close();
  witnesses.close();
  std::cout << n << " requests, " << searched << " searches, " << visits
            << " postings, " << observations << " witnesses\n";
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 5, "Expected base split pilot output");
  run({argv[1], argv[2]}, bool(std::stoul(argv[3])), argv[4]);
} catch (std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
