// Evaluate every contiguous subinterval in one pass over the training text.
// Extending a witnessed prefix requires the very next Mass at that site.
#include "../../position.hpp"
#include <iostream>
#include <vector>

namespace {
using prose::Id;
using prose::Path;
using prose::Reply;
using prose::require;
using Key = std::uint64_t;
using Row = std::array<Id, 15>;
constexpr Id prefix = 1U << 31;
constexpr Id block = 4'194'304;

struct Cell {
  Key key = 0;
  Id first = 0;
  Id remaining = 0;
};

Key pair(Id left, Id right) { return (Key(left) << 32) | right; }

class Trie {
  std::vector<Cell> cells;
  std::vector<Id> slots;
  Id mask;
  Id home(Key key) const {
    key ^= key >> 27;
    key *= 0x9e3779b185ebca87ULL;
    return (key ^ (key >> 32)) & mask;
  }

  Id find(Key key, Id i) const {
    while (slots[i] && cells[slots[i]].key != key)
      i = (i + 1) & mask;
    return i;
  }

  // Literal IDs occupy the lower half of the range. An ID in the upper
  // half denotes a specific prefix stored in this trie.
  Id add(Id parent, Id left, Id right) {
    Key key = pair(parent ? parent | prefix : left, right);
    Id &slot = slots[find(key, home(key))];
    if (!slot) {
      slot = cells.size();
      cells.push_back({key});
      ++cells[parent].remaining;
    }
    return slot;
  }

  // Return true exactly once when the entire branch is resolved.
  bool visit(Id id, const Id *data, Id length, Id position) {
    auto &cell = cells[id];
    if (cell.first && !cell.remaining)
      return false;
    if (!cell.first)
      cell.first = position;
    if (cell.remaining && length < 6 && data[length]) {
      Key key = pair(id | prefix, data[length]);
      Id next = slots[find(key, home(key))];
      if (next && visit(next, data, length + 1, position))
        --cell.remaining;
    }
    return !cell.remaining;
  }

  void scan(const Id *data, Id size, Id base) {
    struct Probe {
      Key key;
      Id pos, slot;
    };
    std::array<Probe, 64> batch;
    Id n = 0;
    auto drain = [&] {
      for (Id j = 0; j < n; ++j) {
        auto p = batch[j];
        auto id = slots[find(p.key, p.slot)];
        if (id)
          visit(id, data + p.pos, 2, base + p.pos);
      }
      n = 0;
    };
    for (Id i = 0; i < size; ++i) {
      if (!data[i] || !data[i + 1])
        continue;
      Key key = pair(data[i], data[i + 1]);
      Id s = home(key);
      __builtin_prefetch(&slots[s]);
      batch[n++] = {key, i, s};
      if (n == batch.size())
        drain();
    }
    drain();
  }

public:
  explicit Trie(std::size_t rows) {
    require(rows < prefix / 30, "Too many replies");
    slots.resize(std::bit_ceil(std::max<std::size_t>(1024, rows * 30)));
    mask = slots.size() - 1;
    cells.reserve(1 + 15 * rows);
    cells.emplace_back();
  }

  Row insert(const Reply &reply) {
    for (auto x : reply)
      require(x && x < prefix, "Expected positive Masses below 2^31");
    Row row{};
    Id index = 0;
    for (Id i = 0; i < 5; ++i) {
      Id parent = 0;
      for (Id j = i + 1; j < 6; ++j) {
        parent = add(parent, reply[i], reply[j]);
        row[index++] = parent;
      }
    }
    return row;
  }

  void collect(const Path &path) {
    auto bytes = std::filesystem::file_size(path);
    require(bytes % sizeof(Id) == 0 && bytes / sizeof(Id) < prose::missing,
            "Invalid training size");
    Id size = bytes / sizeof(Id);
    std::ifstream stream(path, std::ios::binary);
    stream.exceptions(std::ios::failbit | std::ios::badbit);
    std::vector<Id> data(block + 5);
    for (Id lo = 0; lo < size;) {
      Id n = std::min(size - lo, block), read = std::min(size - lo, n + 5);
      stream.seekg(Key(lo) * sizeof(Id));
      stream.read(reinterpret_cast<char *>(data.data()), read * sizeof(Id));
      std::fill(data.begin() + read, data.begin() + n + 5, 0);
      scan(data.data(), n, lo);
      lo += n;
      if (lo % (32 * block) == 0 || lo == size)
        std::cerr << lo << " positions\n";
    }
  }

  void write(const Path &output, std::vector<Row> &rows) const {
    prose::Binary stream(output);
    for (auto &row : rows) {
      for (auto &id : row)
        id = cells[id].first;
      stream.add(row);
    }
    stream.close();
    std::cout << "piece queries " << rows.size() * 15 << " distinct "
              << cells.size() - 1 << std::endl;
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4, "Usage: contiguous TEXT SIXES OUTPUT");
  prose::File<Reply> input(argv[2]);
  Trie tree(input.size());
  std::vector<Row> rows;
  rows.reserve(input.size());
  for (auto &row : input.view())
    rows.push_back(tree.insert(row));
  if (!rows.empty())
    tree.collect(argv[1]);
  tree.write(argv[3], rows);
  return 0;
} catch (const std::exception &error) {
  std::cerr << error.what() << '\n';
  return 1;
}
