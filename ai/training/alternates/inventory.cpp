// Count common alphabetic Masses and capital-edged Collections on whole pages.
#include "source.hpp"
#include <unordered_map>

struct Entry {
  Frequency count;
  Id last = UINT32_MAX;
};

constexpr Id bins = 1u << 26;
Id bin(Form x) { return FormHash()(x) & (bins - 1); }

int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error("Expected source, output and minimum pages");
  fs::path source(argv[1]), folder(argv[2]);
  Id limit = std::stoul(argv[3]);
  if (!limit || limit > UINT16_MAX)
    throw std::runtime_error("Invalid minimum");
  auto rows = boundaries(source);
  auto counts = load<Frequency>(folder / "counts");
  auto flags = load<uint8_t>(folder / "flags");
  if (flags.size() != counts.size())
    throw std::runtime_error("Invalid word flags");
  std::vector<std::pair<Form, Frequency>> found;
  for (Id k = 1; k < counts.size(); k++) {
    if (counts[k].pages < limit)
      flags[k] = 0;
    if (flags[k] & 4)
      found.push_back({{k, 0, 0}, counts[k]});
  }
  // Saturating bucket counts only discard items that cannot possibly qualify.
  // All reported counts are taken anew on exact equality of all Masses.
  std::vector<uint16_t> coarse(bins);
  scan(folder, rows, [&](Id, Id, Id, Line a) {
    capitals(a, flags, [&](Id, Form x) {
      auto &n = coarse[bin(x)];
      if (n < limit)
        n++;
    });
  });
  std::cerr << "Nonempty buckets "
            << std::count_if(coarse.begin(), coarse.end(),
                             [](Id c) { return c; })
            << " retaining " << std::count(coarse.begin(), coarse.end(), limit)
            << '\n';
  std::unordered_map<Form, Entry, FormHash> exact;
  scan(folder, rows, [&](Id page, Id, Id, Line a) {
    capitals(a, flags, [&](Id, Form x) {
      if (coarse[bin(x)] < limit)
        return;
      auto &c = exact[x];
      c.count.tokens++;
      if (c.last != page) {
        c.count.pages++;
        c.last = page;
      }
    });
  });
  for (auto &[x, c] : exact)
    if (c.count.pages >= limit)
      found.push_back({x, c.count});
  std::sort(found.begin(), found.end(),
            [](auto a, auto b) { return a.first < b.first; });
  auto out = create(folder / "inventory");
  Total totals[4] = {};
  for (auto &[x, f] : found) {
    out << x[0] << ' ' << x[1] << ' ' << x[2] << ' ' << f.tokens << ' '
        << f.pages << '\n';
    totals[width(x)]++;
  }
  out.close();
  std::cout << found.size() << " candidates " << totals[1] << " singles "
            << totals[2] << " pairs " << totals[3] << " triples\n";
}
