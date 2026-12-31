// Search from a proposed Mass back through chains of preceding positions.
// A separate trie from the left-to-right scanner checks every pair and
// triple again. First occurrence starts at the earliest selected position.
#include "../../../../position.hpp"
#include <iostream>
#include <vector>
namespace {
using prose::File;
using prose::Id;
using prose::Path;
using prose::Reply;
using prose::require;
using Double = std::uint64_t;
using Words = std::vector<Id>;
constexpr Id lookback = 5;
constexpr Id batch_size = 64;

struct Edge {
  Id from, word, distance, node;
};

class Table {
  std::vector<Edge> data = std::vector<Edge>(1024);
  Id mask = data.size() - 1;
  Id count = 0;
  Id slot(Edge e, Id i) const {
    while (data[i].node && (data[i].from != e.from || data[i].word != e.word ||
                            data[i].distance != e.distance))
      i = (i + 1) & mask;
    return i;
  }
  Id hash(Edge e) const {
    Double x = Double(e.from) * 0xc2b2ae3d27d4eb4fULL +
               Double(e.word) * 0x165667b19e3779f9ULL +
               Double(e.distance) * 0x9e3779b185ebca87ULL;
    return (x ^ (x >> 32)) & mask;
  }
  void grow() {
    require(data.size() < (1U << 30), "Too many edges");
    std::vector<Edge> old(data.size() * 2);
    data.swap(old);
    mask = data.size() - 1;
    for (auto e : old)
      if (e.node)
        data[slot(e, hash(e))] = e;
  }

public:
  Id add(Edge e) {
    if (count > mask / 2)
      grow();
    auto &entry = data[slot(e, hash(e))];
    if (!entry.node) {
      entry = e;
      ++count;
    }
    return entry.node;
  }
  Id prefetch(Edge e) const {
    auto s = hash(e);
    __builtin_prefetch(&data[s]);
    return s;
  }
  Id find(Edge e, Id home) const { return data[slot(e, home)].node; }
  Id find(Edge e) const { return find(e, hash(e)); }
};

struct Node {
  Id first = 0, pending = 0, positions = 0;
};

class Requests {
  // The first edge starts at a Mass, all others at a node. The small
  // presence table only skips impossible starts, including on collisions.
  Table first, rest;
  std::vector<Node> nodes{{}};
  Words questions;
  std::vector<uint8_t> needed = std::vector<uint8_t>(1 << 20);
  void insert(const Reply &words, Id set) {
    Id node = 0;
    for (Id d = 1; d <= lookback; ++d) {
      if (!(set & (1U << (d - 1))))
        continue;
      Id parent = node;
      auto &table = node ? rest : first;
      if (!node)
        needed[words[5] % needed.size()] |= 1U << d;
      node = table.add(
          {node ? node : words[5], words[5 - d], d, Id(nodes.size())});
      if (node == nodes.size()) {
        nodes.emplace_back();
        if (parent) {
          ++nodes[parent].pending;
          nodes[parent].positions |= 1U << d;
        }
      }
    }
    questions.push_back(node);
  }

  // Each child has one parent. Once each descendant also has a witness,
  // further training occurrences of this branch can be ignored.
  void match(Id node, const Id *end, Id d, Id position) {
    auto &item = nodes[node];
    if (!item.first)
      item.first = position - d;
    for (Id j = d + 1; item.pending && j <= lookback && *(end - j); ++j) {
      if (!(item.positions & (1U << j)))
        continue;
      Id next = rest.find({node, *(end - j), j, 0});
      if (!next)
        continue;
      const auto &branch = nodes[next];
      if (branch.first && !branch.pending)
        continue;
      match(next, end, j, position);
      if (!branch.pending)
        --item.pending;
    }
  }
  void process(const Id *data, Id n, Id lo) {
    struct Query {
      Edge edge;
      Id index, home;
    };
    std::array<Query, batch_size> queries;
    Id used = 0;
    auto flush = [&] {
      for (Id k = 0; k < used; ++k) {
        auto &q = queries[k];
        Id node = first.find(q.edge, q.home);
        if (node && (!nodes[node].first || nodes[node].pending))
          match(node, data + q.index, q.edge.distance, lo + q.index);
      }
      used = 0;
    };
    for (Id i = 0; i < n; ++i) {
      if (!data[i])
        continue;
      auto mask = needed[data[i] % needed.size()];
      if (!mask)
        continue;
      auto end = data + i;
      for (Id d = 1; d <= lookback && *(end - d); ++d) {
        if (!(mask & (1U << d)))
          continue;
        Edge edge{*end, *(end - d), d, 0};
        queries[used++] = {edge, i, first.prefetch(edge)};
        if (used == queries.size())
          flush();
      }
    }
    flush();
  }

public:
  void read(const Path &path) {
    File<Reply> raw(path);
    require(raw.size() < prose::missing / 31, "Too many questions");
    questions.reserve(raw.size() * 31);
    for (const auto &row : raw.view()) {
      for (auto x : row)
        require(x && x != prose::missing, "Expected real Masses");
      for (Id mask = 1; mask <= 31; ++mask)
        insert(row, mask);
    }
    std::cout << "proposals " << raw.size() << " nodes " << nodes.size() - 1
              << std::endl;
  }
  void scan(const Path &path, Id chunk) {
    auto bytes = std::filesystem::file_size(path);
    require(bytes % sizeof(Id) == 0 && bytes / sizeof(Id) < prose::missing,
            "Invalid training data");
    Id size = bytes / sizeof(Id);
    require(chunk >= lookback && chunk < 1U << 28, "Invalid chunk");
    std::ifstream stream(path, std::ios::binary);
    stream.exceptions(std::ios::badbit | std::ios::failbit);
    Words block(chunk + lookback);
    Id next = 1U << 27;
    for (Id lo = 0; lo < size;) {
      Id n = std::min(size - lo, chunk);
      stream.read(reinterpret_cast<char *>(block.data() + lookback),
                  sizeof(Id) * n);
      process(block.data() + lookback, n, lo);
      lo += n;
      if (lo < size)
        std::copy_n(block.begin() + n, lookback, block.begin());
      if (lo >= next || lo == size) {
        std::cerr << lo << " positions\n";
        next += 1U << 27;
      }
    }
  }
  void save(const Path &path) {
    Id positive = 0;
    for (auto &q : questions) {
      q = nodes[q].first;
      positive += q != 0;
    }
    std::ofstream output(path, std::ios::binary);
    output.exceptions(std::ios::badbit | std::ios::failbit);
    output.write(reinterpret_cast<const char *>(questions.data()),
                 questions.size() * sizeof(Id));
    output.close();
    std::cout << "positive " << positive << " of " << questions.size()
              << std::endl;
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 4 || argc == 5,
          "Usage: observe TRAINING QUESTIONS OUTPUT [CHUNK]");
  Requests answers;
  answers.read(argv[2]);
  answers.scan(argv[1], argc == 5 ? std::stoul(argv[4]) : 1U << 22);
  answers.save(argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
