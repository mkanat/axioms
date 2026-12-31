// Read training sites in ascending order once. No target text, request IDs
// or outcomes are present in this stage.
#include "pack.hpp"
#include <iostream>

namespace {
using namespace vary;
struct Tuple {
  Id p, s, row;
};
static_assert(sizeof(Tuple) == 12);
void pack(const Path &root, const Path &origins, const Path &dest) {
  Source source{root, "train"};
  Text train(source.index());
  auto text = train.words.view();
  File<Id> pages(source.target() / "pages");
  require(pages.size() == train.rows(), "Training page count");
  File<Tuple> sites(origins);
  Binary out(dest);
  Id previous = 0, prior_shift = 0;
  for (auto [p, s, row] : sites.view()) {
    require((p > previous || (p == previous && s > prior_shift)) && 6 <= s &&
                s <= 31 && row < train.rows(),
            "Unexpected training order or displacement");
    previous = p;
    prior_shift = s;
    Id end = train.starts[row + 1] - 1;
    require(train.starts[row] <= p && uint64_t(p) + s + 3 <= end &&
                !text[end] &&
                std::ranges::equal(text.subspan(p, 3), text.subspan(p + s, 3)),
            "Invalid training occurrence");
    Placement x{p, s, row, pages[row], {}, {}, {}};
    std::copy_n(text.begin() + p, 6, x.g.begin());
    std::copy_n(text.begin() + p + 6, s - 6, x.gap.begin());
    std::copy_n(text.begin() + p + s + 3, std::min(3u, end - p - s - 3),
                x.rest.begin());
    out.add(x);
  }
  out.close();
  std::cout << sites.size() << " training sites\n";
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 4, "Expected training root, sites and output");
  pack(argv[1], argv[2], argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
