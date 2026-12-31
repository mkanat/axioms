// Find the first shorter alignment separating the original and changed replies.
// The target paragraphs, their lengths and the overlap screen are never opened.
#include "tie_changes.hpp"
#include "catalog.hpp"
#include <iostream>

namespace literal::change {
void run(const Path &base, const std::string &split, const Path &out) {
  Path d = base / "prose" / "literal";
  Training train(base / "links" / "index", base / "prose" / "train" / "pages");
  live::Catalog index(d / "catalog", train);
  Map<Reply> one(d / (split + ".one")), three(d / (split + ".three"));
  Map<check::Extra> extra(d / (split + ".extra"));
  Map<ties::Both> ties(d / (split + ".ties"));
  if (one.n != three.n || one.n != extra.n || one.n != ties.n)
    throw std::runtime_error("Unequal decision sets");
  std::ofstream data(out, std::ios::binary);
  data.exceptions(std::ios::badbit | std::ios::failbit);
  std::array<Wide, 4> done{};
  for (Id i = 0; i < one.n; ++i) {
    auto &a = one.base[i], &b = three.base[i];
    auto &x = extra.base[i];
    auto articles = [&](Id width) -> Id {
      return width <= b.width ? 3 : width <= x.two.width ? 2 : 1;
    };
    auto add = [&](Id j, const Reply &c, Id after) {
      bool column = j % 2 == 0;
      Id before = column ? c.column : c.whole, width = c.width;
      if (before == after)
        return;
      if (!before || !after || width < 2 || !(c.flags & (column ? 4 : 1)) ||
          articles(width) != std::min(c.pages, 3u))
        throw std::runtime_error("Change outside a tie");
      Id votes = column ? c.first_votes : c.votes;
      auto old = index.table.support(before, width, column);
      auto next = index.table.support(after, width, column);
      if (old.front() < votes || next.front() < votes ||
          !std::ranges::is_sorted(old) || !std::ranges::is_sorted(next))
        throw std::runtime_error("Count fell at a shorter alignment");
      Id k = 0;
      while (k < old.size() && old[k] == next[k])
        ++k;
      if (k == old.size() || old[k] >= next[k])
        throw std::runtime_error("Recount disagrees with Short");
      Id decisive = width - k - 1;
      Change evidence{i,
                      j,
                      before,
                      after,
                      width,
                      decisive,
                      votes,
                      k ? old[k - 1] : votes,
                      old[k],
                      next[k],
                      old.back(),
                      next.back(),
                      articles(width),
                      articles(decisive)};
      data.write(reinterpret_cast<const char *>(&evidence), sizeof(evidence));
      ++done[j];
    };
    auto &r = ties.base[i];
    add(0, a, r.one.column);
    add(1, a, r.one.whole);
    add(2, b, r.three.column);
    add(3, b, r.three.whole);
    if ((i + 1) % 5000000 == 0)
      std::cerr << i + 1 << " openings checked\n";
  }
  data.close();
  std::cerr << "Short changes";
  for (Wide n : done)
    std::cerr << ' ' << n;
  std::cerr << '\n';
}
} // namespace literal::change

int main(int argc, char **argv) try {
  if (argc != 4)
    throw std::runtime_error("Give training root, split and output file");
  literal::change::run(argv[1], argv[2], argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
