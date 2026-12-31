// This second pass reads no development paragraphs or held-out answers.
#include "slot.hpp"
#include <iostream>
#include <set>

namespace {
using namespace slot;
struct Cells {
  Id xf, yz, xz, yf;
};
struct Record {
  Id i;
  Cells exact_forward, exact_backward, every_forward, every_backward;
};
static_assert(sizeof(Record) == 17 * sizeof(Id));

struct Count {
  const Frame &r;
  const Text &train;
  Span pages, positions, offsets, words;
  Id page(Id p) const { return pages[train.row_at(p)]; }
  Cells measure(Id f, bool forward) const {
    std::set<Id> xf, yz, xz, yf;
    Id home = page(r.donor);
    auto q = words.subspan(r.donor + 2 - r.d, r.d - 1);
    for (Id x : {r.x, r.y}) {
      for (Id p : positions.subspan(offsets[x], offsets[x + 1] - offsets[x])) {
        if ((forward && uint64_t(p) + r.d >= words.size()) ||
            (!forward && p < r.d))
          continue;
        Id endpoint = forward ? p + r.d : p - r.d;
        Id z = words[endpoint];
        if (z != f && z != r.z)
          continue;
        auto b = words.subspan(std::min(p, endpoint) + 1, r.d - 1);
        if (std::ranges::equal(q, b) || std::ranges::find(b, 0) != b.end())
          continue;
        Id site = page(p);
        if (site == home)
          continue;
        (x == r.x ? (z == f ? xf : xz) : (z == f ? yf : yz)).insert(site);
      }
    }
    return {Id(xf.size()), Id(yz.size()), Id(xz.size()), Id(yf.size())};
  }
};

void run(const Path &root, const Path &study, const Path &output) {
  Source source{root, ""};
  Text train(source.index());
  File<Id> pages(source.dir() / "train" / "pages"),
      counts(source.index() / "counts"),
      positions(source.index() / "positions");
  File<Frame> records(study / "observations");
  require(train.rows() == pages.size(), "Incorrect number of training pages");
  Binary out(output);
  Id n = 0;
  for (auto &r : records.view()) {
    Id f = r.methods[exact].f, g = r.methods[every].f;
    if (!f)
      continue;
    require(g, "Missing alternative");
    Count scan{r,
               train,
               pages.view(),
               positions.view(),
               counts.view(),
               train.words.view()};
    Record rec{r.i, scan.measure(f, true), scan.measure(f, false), {}, {}};
    rec.every_forward = f == g ? rec.exact_forward : scan.measure(g, true);
    rec.every_backward = f == g ? rec.exact_backward : scan.measure(g, false);
    require(rec.exact_forward.xf && rec.exact_forward.yz &&
                rec.every_forward.xf,
            "First witnesses missing");
    out.add(rec);
    ++n;
  }
  out.close();
  std::cout << n << " eligible\n";
}
} // namespace
int main(int argc, char **argv) try {
  prose::require(argc == 4, "Expected base slot_work output");
  run(argv[1], argv[2], argv[3]);
} catch (std::exception &err) {
  std::cerr << err.what() << '\n';
  return 1;
}
