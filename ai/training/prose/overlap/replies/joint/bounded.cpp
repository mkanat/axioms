// Alternative to reconstructing a large Python dictionary for each audit.
// Witnesses already occur in strict (a,b,c) order. Binary search checks the
// full three IDs and every required displacement in the original file.
#include "../../../position.hpp"
#include <iostream>

namespace {
using namespace prose;
using Key = std::array<Id, 3>;
struct Record {
  Key words;
  std::array<Id, 10> first;
};
static_assert(sizeof(Record) == 52);

bool occurs(std::span<const Record> records, Key words, Id middle, Id last) {
  auto item =
      std::lower_bound(records.begin(), records.end(), words,
                       [](const Record &r, Key key) { return r.words < key; });
  if (item == records.end() || item->words != words)
    throw std::runtime_error("Missing ordered triple");
  int slot = 0;
  for (Id k = 2; k <= 5; ++k)
    for (Id j = 1; j < k; ++j) {
      if (j == middle && k == last)
        return item->first[slot] != 0;
      ++slot;
    }
  throw std::runtime_error("Invalid offsets");
}

template <size_t n, typename Mask>
size_t verify(const Path &dir, std::string name,
              std::span<const Record> records) {
  File<std::array<Id, n>> proposals(dir / name);
  File<Mask> masks(dir / (name + ".cells"));
  require(masks.size() == proposals.size(), "Unexpected number of records");
  for (size_t index = 0; index < proposals.size(); ++index) {
    auto &row = proposals[index];
    Id ordinal = 0;
    Mask expected = 0;
    for (Id i = 0; i < n; ++i)
      for (Id j = i + 1; j < n; ++j)
        for (Id k = j + 1; k < n; ++k) {
          if (k - i > 5 || (n == 10 && (i >= 5 || k < 5)))
            continue;
          Key key{row[i], row[j], row[k]};
          if (occurs(records, key, j - i, k - i))
            expected |= Mask(1) << ordinal;
          ++ordinal;
        }
    if (ordinal != (n == 6 ? 20 : 40) || expected != masks[index])
      throw std::runtime_error("Wrong placement or occupancy");
  }
  return masks.size();
}

void verify_all(const Path &dir) {
  File<Record> records(dir / "witnesses");
  for (size_t i = 1; i < records.size(); ++i)
    if (!(records[i - 1].words < records[i].words))
      throw std::runtime_error("Witness file out of order");
  auto count = verify<6, Id>(dir, "orders", records.view());
  auto cross = verify<10, uint64_t>(dir, "cross", records.view());
  require(count == cross, "Unpaired interior and crossing tables");
  std::cout << "candidate sets checked " << count << std::endl;
}
} // namespace
int main(int argc, char **argv) try {
  prose::require(argc == 2, "Usage: bounded DIRECTORY");
  verify_all(argv[1]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
