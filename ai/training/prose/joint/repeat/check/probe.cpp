// Read only training evidence, an isolated prefix and its literal width.
// Keep synthetic words outside the visible span to detect accidental lookahead.
#include "../collect.hpp"
#include <iostream>

int main(int argc, char **argv) try {
  using namespace linked_positions;
  require(argc == 4, "Use training root, questions and destination");
  const Path base = argv[1], index = base / "links" / "index";
  File<Id> text(index / "text"), counts(index / "counts"),
      positions(index / "positions"), starts(index / "starts"),
      pages(base / "prose" / "train" / "pages"), queries(argv[2]);
  Binary out(argv[3]);
  Search search(text.view(), counts.view(), positions.view());
  auto page = [&](Id p) {
    auto hits = starts.view();
    return pages[std::upper_bound(hits.begin(), hits.end(), p) - hits.begin() -
                 1];
  };
  for (size_t off = 0; off < queries.size();) {
    Id w = queries[off++], n = queries[off++];
    require(n && n >= w && off + n <= queries.size(), "Invalid prompt");
    auto prefix = queries.view().subspan(off, n);
    std::vector<Id> row(prefix.begin(), prefix.end());
    for (Id j = 0; j < 8; ++j)
      row.push_back(1 + (off + j) % 50);
    auto q = Span(row).first(n);
    out.add(search.last(q, w));
    out.add(search.count(q, w, page));
    off += n;
  }
  out.close();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
