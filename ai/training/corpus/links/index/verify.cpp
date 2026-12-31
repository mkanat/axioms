// Check every posting against the integer text without holding both tables.
// Divide absolute positions into equal windows.  The original posting order
// survives in each window and can be reconstructed by reading the list again.
#include "binary.hpp"
#include <iostream>
#include <tuple>

struct Projection {
  Id word, near, far;
};

Path path(const Path &work, size_t i, const char *kind) {
  return work / (std::to_string(i) + kind);
}

void distribute(const Path &positions, const Path &work, size_t n,
                size_t width) {
  std::vector<Output<Id>> blocks;
  blocks.reserve((n + width - 1) / width);
  for (size_t i = 0; i * width < n; ++i)
    blocks.emplace_back(path(work, i, ".locations"));
  Input<Id> all(positions);
  Id p;
  while (all.next(p)) {
    if (p < 2 || p >= n)
      throw std::runtime_error("Invalid position");
    blocks[p / width].put(p);
  }
  for (auto &block : blocks)
    block.close();
}

void project(const Path &text, const Path &work, size_t n, size_t width) {
  std::ifstream in(text, std::ios::binary);
  for (size_t i = 0; i * width < n; ++i) {
    // The two extra positions can straddle a window boundary.  Only the
    // immediate predecessor can tell us if the earlier one is in this row.
    size_t first = i * width - std::min<size_t>(2, i * width);
    size_t stop = std::min(n, (i + 1) * width);
    Table local(stop - first);
    in.seekg(first * sizeof(Id));
    load(in, local.data(), local.size());
    Input<Id> list(path(work, i, ".locations"));
    Output<Projection> out(path(work, i, ".values"));
    Id p;
    while (list.next(p)) {
      if (p < first + 2 || p >= stop)
        throw std::runtime_error("Position in the wrong window");
      size_t j = p - first;
      Id near = local[j - 1];
      out.put({local[j], near, near ? local[j - 2] : 0});
    }
    out.close();
  }
}

// Every listed position is a real token with its actual spelling. Strict
// order excludes duplicates even among tied projections. The total number of
// entries then implies all source positions are present.
void verify(const Path &positions, const Path &work, const Table &counts,
            size_t n, size_t width) {
  std::vector<Input<Projection>> blocks;
  blocks.reserve((n + width - 1) / width);
  for (size_t i = 0; i * width < n; ++i)
    blocks.emplace_back(path(work, i, ".values"));
  Input<Id> all(positions);
  size_t rank = 0;
  Id p;
  Projection z;
  std::tuple<Id, Id, Id, Id> previous{};
  while (all.next(p)) {
    if (!blocks.at(p / width).next(z) || !z.word ||
        z.word >= counts.size() - 1 || rank < counts[z.word] ||
        rank >= counts[z.word + 1])
      throw std::runtime_error("Wrong spelling at rank " +
                               std::to_string(rank));
    std::tuple key(z.word, z.near, z.far, p);
    if (previous >= key)
      throw std::runtime_error("Repeated or unordered position at rank " +
                               std::to_string(rank));
    previous = key;
    ++rank;
  }
  for (auto &block : blocks)
    if (block.next(z))
      throw std::runtime_error("Surplus positions");
  if (rank != counts.back())
    throw std::runtime_error("Wrong posting count");
  std::cout << "Verified order for " << rank << " positions\n";
}

int main(int argc, char **argv) try {
  if (argc != 5)
    throw std::runtime_error(
        "Expected index, scratch, postings and window width");
  Path root(argv[1]), work(argv[2]), positions(argv[3]);
  size_t width = std::stoull(argv[4]);
  auto n = length<Id>(root / "text");
  auto counts = read(root / "counts");
  if (width < 1 || width > 250000000 || n < 2 || counts.size() < 2 ||
      length<Id>(positions) != counts.back())
    throw std::runtime_error("Invalid verification inputs");
  distribute(positions, work, n, width);
  std::cout << "Grouped by text window" << std::endl;
  project(root / "text", work, n, width);
  std::cout << "Recovered all predecessor columns" << std::endl;
  verify(positions, work, counts, n, width);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
