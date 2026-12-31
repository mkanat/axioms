// Match two exact endpoints, then extend from the central choice toward the
// outer origin. Each path stores its earliest single-occurrence witnesses.
#include "binary.hpp"
#include <algorithm>
#include <array>
#include <iostream>
#include <set>

constexpr Id chunk = 4'194'304;
constexpr Id farthest = 16;
constexpr Id vocabularyLimit = 1u << 29;

struct Query {
  Id distance, targetRight, radius, left, right;
  std::array<Id, 5> inner;
};
using PathIds = std::array<Id, 7>; // depths 0..5 and reversed endpoints at 6
static_assert(sizeof(Query) == 40 && sizeof(PathIds) == 28);

Wide endpoints(Id left, Id right, Id d) {
  return (Wide(d) << 58) | (Wide(left) << 29) | right;
}
Wide extension(Id parent, Id code, Id side) {
  return (Wide(parent) << 32) | (Wide(code) << 1) | side;
}

class Table {
  struct Slot {
    Wide key = 0;
    Id id = 0;
  };
  std::vector<Slot> slots;
  Id last;

  Id locate(Wide key, Id i) const {
    while (slots[i].key && slots[i].key != key)
      i = (i + 1) & last;
    return i;
  }

public:
  explicit Table(std::size_t n)
      : slots(std::bit_ceil(2 * n)), last(slots.size() - 1) {}

  Id home(Wide key) const {
    key = (key ^ (key >> 27)) * 0x9e3779b185ebca87ULL;
    return (key ^ (key >> 32)) & last;
  }
  Id prefetch(Wide key) const {
    Id slot = home(key);
    __builtin_prefetch(&slots[slot]);
    return slot;
  }
  Id get(Wide key, Id start) const { return slots[locate(key, start)].id; }

  Id insert(Wide key, Id nextId) {
    Slot &slot = slots[locate(key, home(key))];
    if (!slot.key)
      slot = {key, nextId};
    return slot.id;
  }
};

struct Node {
  Id first = 0;
  Id remaining[2]{};
};

class Search {
  Table roots, children;
  std::vector<Node> nodes;
  std::vector<PathIds> paths;
  Words distances;

  Id id(Table &table, Wide key) {
    Id i = table.insert(key, nodes.size());
    if (i == nodes.size())
      nodes.emplace_back();
    return i;
  }

  // Each transition is a particular further Mass. Once all the requested
  // extensions have their earliest witness, a path need never be visited again.
  void extend(Id parent, Id side, const Id *token, Id start) {
    Wide key = extension(parent, *token, side);
    Id child = children.get(key, children.home(key));
    if (!child)
      return;
    auto &node = nodes[child];
    if (node.first && !node.remaining[side])
      return;
    if (!node.first)
      node.first = start;
    if (node.remaining[side])
      extend(child, side, token + (side ? -1 : 1), start);
    if (!node.remaining[side])
      --nodes[parent].remaining[side];
  }

  void visit(const Id *text, Id n, Id lo) {
    struct Probe {
      Wide key;
      Id home, pos, distance;
    };
    std::array<Probe, 64> batch;
    Id used = 0;
    auto drain = [&] {
      for (Id i = 0; i < used; ++i) {
        const Probe &p = batch[i];
        Id root = roots.get(p.key, p.home);
        if (!root)
          continue;
        auto &node = nodes[root];
        Id start = lo + p.pos;
        if (!node.first)
          node.first = start;
        if (node.remaining[0])
          extend(root, 0, text + p.pos + 1, start);
        if (node.remaining[1])
          extend(root, 1, text + p.pos + p.distance - 1, start);
      }
      used = 0;
    };
    Id stop = 0;
    for (Id i = 0; i < n; ++i) {
      if (i >= stop) {
        stop = i;
        while (stop < n + farthest && text[stop])
          ++stop;
      }
      for (Id d : distances) {
        if (i + d >= stop)
          break;
        Wide key = endpoints(text[i], text[i + d], d);
        batch[used++] = {key, roots.prefetch(key), i, d};
        if (used == batch.size())
          drain();
      }
    }
    drain();
  }

public:
  explicit Search(const std::vector<Query> &queries)
      : roots(2 * queries.size()), children(5 * queries.size()), nodes(1),
        paths(queries.size()) {
    nodes.reserve(1 + 7 * queries.size());
    std::set<Id> spans;
    for (std::size_t i = 0; i < queries.size(); ++i) {
      auto &q = queries[i];
      auto &p = paths[i];
      Id d = q.distance, side = q.targetRight;
      check(q.radius >= 2 && q.radius <= 5 && d > q.radius && d <= farthest &&
                side <= 1,
            "Invalid span");
      check(q.left && q.right && q.left < vocabularyLimit &&
                q.right < vocabularyLimit,
            "Invalid endpoint");
      spans.insert(d);
      p[0] = id(roots, endpoints(q.left, q.right, d));
      p[6] = id(roots, endpoints(q.right, q.left, d));
      for (Id j = 0; j < q.radius; ++j) {
        Id code = q.inner[j];
        check(code && code < vocabularyLimit, "Invalid intervening Mass");
        Wide key = extension(p[j], code, side);
        Id before = nodes.size();
        p[j + 1] = id(children, key);
        if (p[j + 1] == before)
          ++nodes[p[j]].remaining[side];
      }
    }
    distances.assign(spans.begin(), spans.end());
    std::cout << "queries " << queries.size() << " distinct observations "
              << nodes.size() - 1 << std::endl;
  }

  void scan(const Path &text) {
    Id n = count<Id>(text);
    std::ifstream source(text, std::ios::binary);
    Words data(chunk + farthest);
    for (Id lo = 0; lo < n && !distances.empty();) {
      Id size = std::min(chunk, n - lo),
         read = std::min(size + farthest, n - lo);
      source.seekg(Wide(lo) * sizeof(Id));
      check(bool(source.read(reinterpret_cast<char *>(data.data()),
                             read * sizeof(Id))),
            "Incomplete text");
      std::fill(data.begin() + read, data.begin() + size + farthest, 0);
      check(*std::max_element(data.begin(), data.begin() + read) <
                vocabularyLimit,
            "ID out of range");
      visit(data.data(), size, lo);
      lo += size;
      if (lo % (chunk * 32) == 0 || lo == n)
        std::cerr << lo << " training positions\n";
    }
  }

  void publish(const Path &file) {
    for (auto &p : paths)
      for (auto &entry : p)
        entry = nodes[entry].first;
    save(file, paths);
  }
};

int main(int argc, char **argv) try {
  check(argc == 4, "Usage: observe TRAIN-TEXT QUERIES WITNESSES");
  Search search(read<Query>(argv[2]));
  search.scan(argv[1]);
  search.publish(argv[3]);
  return 0;
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
