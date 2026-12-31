// Human-readable inventory of every recurring pair. Keep the source
// phrase together even though the working files need not be alphabetical.
#include "elect.hpp"
namespace {
using namespace roles;
void publish(Path dir, Path ledger) {
  Words names(dir);
  std::map<Link, Id> initial;
  std::set<Link> final;
  for (Id pass = 1; pass <= 3; ++pass)
    for (auto &e :
         read<Elected>(dir / ("p" + std::to_string(pass) + ".fraction"))) {
      initial.try_emplace(e.pair, pass);
      if (pass == 3)
        final.insert(e.pair);
    }
  auto records = read<Summary>(dir / "p3");
  auto counts = read<Exposure>(dir / "p3.f");
  require(records.size() == counts.size(), "Mismatched counts");
  std::ofstream out(ledger);
  out << "source\ttarget\tpass\tpages\torigins\tpositions\tpages_x\tpages_"
         "y\tchosen\tsame_origins\tsame_pages\tdx\tdy\tjoint\n";
  Id found = 0;
  for (size_t i = 0; i < records.size(); ++i) {
    auto &s = records[i];
    auto &e = s.record;
    auto &k = e.pair;
    auto &a = counts[i];
    auto it = initial.find(k);
    bool chosen = final.contains(k);
    found += chosen;
    out << names.show(k.x) << '\t' << names.show(k.y) << '\t'
        << (it == initial.end() ? 0 : it->second) << '\t' << e.pages << '\t'
        << e.origins << '\t' << s.positions << '\t' << a.x << '\t' << a.y
        << '\t' << chosen << '\t' << e.maximum << '\t' << s.articles_at_shape
        << '\t' << prose(e.shape) << '\t' << short_row(e.shape) << '\t'
        << a.both << '\n';
  }
  out.close();
  require(!!out && found == final.size(), "Missing published edges");
}
} // namespace
int main(int argc, char **argv) try {
  roles::require(argc == 3, "Need directory, ledger");
  publish(argv[1], argv[2]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
