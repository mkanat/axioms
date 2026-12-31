// One training pass to extend every requested triple to four, five or six
// specified positions. Each extension belongs to the same training site.
#include "../../position.hpp"
#include <iostream>
#include <vector>

namespace {
using prose::File;
using prose::Id;
using prose::Path;
using prose::require;
using prose::Span;
using Key = std::array<Id, 4>;
using Words = std::vector<Id>;
using Wide = std::uint64_t;
constexpr Id chunk = 4'194'304;

struct Slot {
  Key key{};
  Id id = 0;
};

// A root key is (a,b,c,shape). An extension key is (node,mass,gap,0).
// Check all fields after hashing. The root table is small enough to probe
// independently of the much larger table of possible extensions.
class Table {
  std::vector<Slot> slots = std::vector<Slot>(1024);
  Id used = 0, mask = slots.size() - 1;

  void grow() {
    require(slots.size() < (1U << 30), "Too many nodes");
    std::vector<Slot> old(slots.size() * 2);
    old.swap(slots);
    mask = slots.size() - 1;
    for (const auto &entry : old)
      if (entry.id)
        slots[find(entry.key, home(entry.key))] = entry;
  }

  Id find(Key key, Id i) const {
    while (slots[i].id && slots[i].key != key)
      i = (i + 1) & mask;
    return i;
  }

public:
  Id home(Key key) const {
    Wide x = key[0] * 0x9e3779b185ebca87ULL + key[1] * 0xc2b2ae3d27d4eb4fULL;
    x ^= key[2] * 0x165667b19e3779f9ULL + key[3] * 0x27d4eb2f165667c5ULL;
    return (x ^ (x >> 32)) & mask;
  }

  Id prefetch(Key key) const {
    Id slot = home(key);
    __builtin_prefetch(&slots[slot]);
    return slot;
  }

  Id lookup(Key key, Id i) const { return slots[find(key, i)].id; }

  Id insert(Key key, Id next) {
    if (used > mask / 2)
      grow();
    auto &entry = slots[find(key, home(key))];
    if (!entry.id) {
      entry = {key, next};
      ++used;
    }
    return entry.id;
  }
};

struct Node {
  Id first = 0;
  Id gaps = 0;
  Id pending = 0;
};

Key root(Id a, Id b, Id c, Id m, Id d) { return {a, b, c, m + 8 * d}; }

class Tree {
  Table roots, extensions;
  std::vector<Node> nodes{{}};

  // A whole subtree can be retired as soon as every descendant has a
  // witness. No node is shared between two parents.
  void extend(Id id, const Id *data, Id d, Id pos) {
    auto &node = nodes[id];
    for (Id s = d + 1; node.pending && s <= 5 && data[s]; ++s) {
      Id gap = s - d;
      if (!(node.gaps & (1U << gap)))
        continue;
      Key key{id, data[s], gap, 0};
      Id child = extensions.lookup(key, extensions.home(key));
      if (!child)
        continue;
      auto &next = nodes[child];
      if (!next.pending && next.first)
        continue;
      if (!next.first)
        next.first = pos;
      if (next.pending)
        extend(child, data, s, pos);
      if (!next.pending)
        --node.pending;
    }
  }

  void block(const Id *data, Id n, Id start) {
    struct Query {
      Key key;
      Id i, d, slot;
    };
    std::array<Query, 64> batch;
    Id used = 0;
    auto drain = [&] {
      for (Id i = 0; i < used; ++i) {
        auto &q = batch[i];
        Id id = roots.lookup(q.key, q.slot);
        if (id && nodes[id].pending)
          extend(id, data + q.i, q.d, start + q.i);
      }
      used = 0;
    };
    for (Id i = 0; i < n; ++i) {
      if (!data[i] || !data[i + 1])
        continue;
      // At least one further Mass must fit after the first three.
      for (Id d = 2; d <= 4 && data[i + d] && data[i + d + 1]; ++d)
        for (Id m = 1; m < d; ++m) {
          Key key = root(data[i], data[i + m], data[i + d], m, d);
          batch[used++] = {key, i, d, roots.prefetch(key)};
          if (used == batch.size())
            drain();
        }
    }
    drain();
  }

public:
  Id add(Span row, Span indexes) {
    Id a = indexes[0], b = indexes[1], c = indexes[2], d = c;
    Id id =
        roots.insert(root(row[a], row[b], row[c], b - a, c - a), nodes.size());
    if (id == nodes.size())
      nodes.emplace_back();
    for (Id s : indexes.subspan(3)) {
      Id gap = s - d;
      Id child = extensions.insert({id, row[s], gap, 0}, nodes.size());
      if (child == nodes.size()) {
        nodes[id].gaps |= 1U << gap;
        ++nodes[id].pending;
        nodes.emplace_back();
      }
      id = child;
      d = s;
    }
    return id;
  }

  void collect(const Path &training) {
    auto bytes = std::filesystem::file_size(training);
    require(bytes % sizeof(Id) == 0 && bytes / sizeof(Id) < prose::missing,
            "Invalid training text");
    Id size = bytes / sizeof(Id);
    std::cout << "nodes " << nodes.size() - 1 << std::endl;
    std::ifstream stream(training, std::ios::binary);
    stream.exceptions(std::ios::badbit | std::ios::failbit);
    Words data(chunk + 5);
    for (Id lo = 0; lo < size;) {
      Id n = std::min(chunk, size - lo);
      Id read = std::min(n + 5, size - lo);
      stream.seekg(Wide(lo) * sizeof(Id));
      stream.read(reinterpret_cast<char *>(data.data()), read * sizeof(Id));
      std::fill(data.begin() + read, data.begin() + n + 5, 0);
      block(data.data(), n, lo);
      lo += n;
      if (lo % (32 * chunk) == 0 || lo == size)
        std::cerr << lo << " positions\n";
    }
  }

  void save(const Path &path, Words &queries) const {
    std::size_t count = 0;
    for (auto &id : queries) {
      id = nodes[id].first;
      count += id != 0;
    }
    std::ofstream out(path, std::ios::binary);
    out.exceptions(std::ios::badbit | std::ios::failbit);
    out.write(reinterpret_cast<const char *>(queries.data()),
              queries.size() * sizeof(Id));
    out.close();
    std::cout << path.filename() << " cells " << queries.size() << " positive "
              << count << '\n';
  }
};

// Enumerate sets lexicographically, grouped by size.
std::vector<Words> shapes(Id n) {
  std::vector<Words> result;
  for (Id k = 4; k <= 6; ++k) {
    Words picks;
    auto extend = [&](auto &self, Id next) -> void {
      if (picks.size() == k) {
        if (picks.at(k - 1) - picks.at(0) <= 5 &&
            (n == 6 || (picks.at(0) < 5 && picks.at(k - 1) >= 5)))
          result.push_back(picks);
        return;
      }
      for (Id i = next; i < n; ++i) {
        picks.push_back(i);
        self(self, i + 1);
        picks.pop_back();
      }
    };
    extend(extend, 0);
  }
  require(result.size() == (n == 6 ? 22 : 74), "Wrong number of sets");
  return result;
}

Words prepare(Tree &tree, const Path &path, Id n) {
  auto indexes = shapes(n);
  File<Id> file(path);
  require(file.size() % n == 0, "Incomplete input");
  Words cells;
  cells.reserve((file.size() / n) * indexes.size());
  for (std::size_t i = 0; i < file.size(); i += n) {
    Span row = file.view().subspan(i, n);
    for (Id mass : row)
      require(mass && mass != prose::missing, "Expected a real Mass");
    for (auto &positions : indexes)
      cells.push_back(tree.add(row, positions));
  }
  return cells;
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4, "Usage: observe TRAINING COLLECTIONS OUTPUT");
  Path source = argv[2], out = argv[3];
  Tree tree;
  Words orders = prepare(tree, source / "orders", 6);
  Words cross = prepare(tree, source / "cross", 10);
  tree.collect(argv[1]);
  tree.save(out / "orders", orders);
  tree.save(out / "cross", cross);
  return 0;
} catch (const std::exception &error) {
  std::cerr << error.what() << '\n';
  return 1;
}
