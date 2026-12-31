// Save the words each physical donor proposes before opening any links.
#include "../format.hpp"

namespace placement {
using namespace prose;
struct Header {
  Id number, row, cut, width, n;
};
struct Choice {
  Id site;
  Reply words;
};
static_assert(sizeof(Header) == 20 && sizeof(Choice) == 28);

void run(Source source, const Path &open, const Path &earlier,
         const Path &dest) {
  opening::Training train(source, open);
  Text target(source.target());
  File<Id> ties(open / (source.split + ".ties"));
  File<opening::Site> sites(open / "sites");
  File<meaning::Original> prior(earlier / (source.split + ".ballots"));
  Binary out(dest);
  size_t i = 0, total = 0;
  std::vector<Choice> offers;
  for (auto &q : prior.view()) {
    while (i < ties.size() && ties[i] < q.number)
      i += size_t(ties[i + 1]) + 2;
    require(i + 2 <= ties.size() && ties[i] == q.number &&
                i + 2 + ties[i + 1] <= ties.size(),
            "Missing observation");
    Id n = ties[i + 1];
    size_t a = target.starts[q.row];
    require(a + q.cut < target.starts[q.row + 1] &&
                a + q.cut - q.row - 3 == q.number && q.width > 0 &&
                q.width <= q.cut,
            "Wrong opening");
    Span x = target.words.view().subspan(a, q.width);
    offers.clear();
    for (Id k : ties.view().subspan(i + 2, n)) {
      if (!offers.empty() && k <= offers.back().site)
        throw std::runtime_error("Training addresses out of order");
      auto reply = opening::proposal(train, sites[k], q.width);
      offers.push_back({k, opening::surface(reply, x)});
    }
    for (size_t t = 0; t < q.winners.size(); ++t) {
      Id k = q.winners[t];
      auto found = std::ranges::lower_bound(offers, k, {}, &Choice::site);
      if (found == offers.end() || found->site != k ||
          found->words != q.replies[t])
        throw std::runtime_error("Prior proposal changed");
    }
    out.add(Header{q.number, q.row, q.cut, q.width, n});
    for (auto &v : offers)
      out.add(v);
    total += n;
    i += size_t(n) + 2;
  }
  out.close();
  std::cout << prior.size() << " openings " << total << " proposals "
            << prior.size() * 19 << " earlier replies matched\n";
}
} // namespace placement

int main(int argc, char **argv) try {
  prose::require(argc == 6,
                 "Expected source, split, openings, ballots and destination");
  placement::run({argv[1], argv[2]}, argv[3], argv[4], argv[5]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
