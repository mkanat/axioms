// Retain the same number of different pages per spelling. The first
// occurrence of the spelling represents that page.
#include "views.hpp"
#include <random>

struct Order {
  Id page = UINT32_MAX, seen = 0, tokens = 0;
};

int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error("Expected source, output and sample size");
  fs::path source(argv[1]), folder(argv[2]);
  Id size = std::stoul(argv[3]);
  if (!size)
    throw std::runtime_error("Empty sample");
  auto rows = boundaries(source);
  Inventory inv(folder);
  std::vector<Order> order(inv.form.size());
  std::vector<Observation> examples(inv.form.size() * size);
  std::mt19937_64 random(20261231);
  scan(folder, rows, [&](Id page, Id row, Id, Line a) {
    inv.all(a, [&](Id i, Id u) {
      auto &s = order[u];
      s.tokens++;
      if (s.page == page)
        return;
      s.page = page;
      s.seen++;
      Id k = s.seen <= size ? s.seen - 1 : random() % s.seen;
      if (k >= size)
        return;
      Id w = width(inv.form[u]);
      examples[u * size + k] = {page, row, i, window(a, i, w, 0),
                                window(a, i, w, 6)};
    });
  });
  auto out = create(folder / "sample");
  for (Id u = 0; u < inv.form.size(); u++) {
    if (order[u].seen != inv.freq[u].pages ||
        order[u].tokens != inv.freq[u].tokens || order[u].seen < size)
      throw std::runtime_error("Inconsistent page or occurrence count");
    auto p = examples.begin() + u * size;
    std::sort(p, p + size, [](auto &a, auto &b) { return a.page < b.page; });
    for (auto it = p; it != p + size; it++)
      emit(out, *it);
  }
  out.close();
  std::cout << inv.form.size() << " forms " << size << " different pages each "
            << examples.size() << " occurrences\n";
}
