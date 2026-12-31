// Like overlap/collections/observe.cpp, look up every requested Collection
// in one pass over training. Here all triples end at the proposal. Include
// immediate End and counts for pairs, triples and displaced controls.
#include "matrix.hpp"
#include <iostream>
#include <numeric>

namespace {
using namespace shapes;
using Frequencies = std::array<Id, pairs>;
constexpr Id block_size = 4'194'304;

std::vector<Key> questions(const Requests &q) {
  std::vector<Key> keys;
  keys.reserve(q.options.size() * (pairs + length));
  for (auto &f : q.frames.view())
    for (Id i = f.begin; i < f.begin + f.n; ++i)
      ask(f.visible, q.options[i].mass, [&](Key x, Id) { keys.push_back(x); });
  std::sort(keys.begin(), keys.end());
  keys.erase(std::unique(keys.begin(), keys.end()), keys.end());
  return keys;
}

struct Slot {
  Key key{};
  Id number = 0;
};

class Table {
  std::vector<Slot> slots;
  Id last;
  std::vector<Frequencies> counts;

  Id first(Key x) const {
    Wide m = Wide(x.a) * 0x9e3779b185ebca87ULL +
             Wide(x.b) * 0xc2b2ae3d27d4eb4fULL +
             Wide(x.y) * 0x165667b19e3779f9ULL;
    return Id(m ^ (m >> 32)) & last;
  }
  Id location(Key x, Id i) const {
    while (slots[i].key.a && slots[i].key != x)
      i = (i + 1) & last;
    return i;
  }
  struct Probe {
    Key key;
    Id position;
    Id cell;
  };

  // Every requested triple also has a request for its (first,last) pair.
  // Batch probes to overlap cache misses. A hit on an ordered pair at ANY
  // separation licenses the search for its triples at this separation.
  struct Collect {
    Table &table;
    const Id *text;
    std::array<Probe, 128> pairs, triples;
    Id pending = 0, added = 0;
    Collect(Table &data, const Id *start) : table(data), text(start) {}
    void drain_triples() {
      for (Id i = 0; i < added; ++i) {
        auto p = triples[i];
        const auto &s = table.slots[table.location(p.key, p.position)];
        if (s.key.a)
          ++table.counts[s.number][p.cell];
      }
      added = 0;
    }
    void drain_pairs() {
      for (Id i = 0; i < pending; ++i) {
        auto p = pairs[i];
        auto a = table.slots[table.location(p.key, p.position)];
        if (!a.key.a)
          continue;
        // p.key.b stores zero. The packed cell holds start and d-1.
        Id d = (p.cell & 7u) + 1, origin = p.cell >> 3;
        ++table.counts[a.number][d - 1];
        for (Id j = 1; j < d; ++j) {
          Key triple{p.key.a, text[origin + j], p.key.y};
          Id at = table.first(triple);
          __builtin_prefetch(&table.slots[at]);
          triples[added++] = {triple, at, shape(d, j)};
          if (added == triples.size())
            drain_triples();
        }
      }
      pending = 0;
    }
    void add(Id origin, Id d) {
      Key pair{text[origin], 0, text[origin + d]};
      Id i = table.first(pair);
      __builtin_prefetch(&table.slots[i]);
      pairs[pending++] = {pair, i, (origin << 3) | (d - 1)};
      if (pending == pairs.size())
        drain_pairs();
    }
  };

public:
  explicit Table(const std::vector<Key> &keys)
      : slots(std::bit_ceil(keys.size() * 2)), last(slots.size() - 1),
        counts(keys.size()) {
    std::cout << keys.size() << " keys, "
              << slots.size() * sizeof(Slot) +
                     counts.size() * sizeof(Frequencies)
              << " bytes\n"
              << std::flush;
    for (Id i = 0; i < keys.size(); ++i)
      slots[location(keys[i], first(keys[i]))] = {keys[i], i};
  }

  void scan(const Path &source) {
    auto bytes = std::filesystem::file_size(source);
    require(bytes % sizeof(Id) == 0 && bytes / sizeof(Id) < missing,
            "Malformed training text");
    Id size = bytes / sizeof(Id);
    std::ifstream stream(source, std::ios::binary);
    stream.exceptions(std::ios::failbit | std::ios::badbit);
    std::vector<Id> text(block_size + length);
    for (Id start = 0; start < size;) {
      Id n = std::min(size - start, block_size);
      Id want = std::min(size - start, n + length);
      stream.seekg(Wide(start) * sizeof(Id));
      stream.read(reinterpret_cast<char *>(text.data()), want * sizeof(Id));
      std::fill(text.begin() + want, text.end(), 0);
      Collect visit(*this, text.data());
      for (Id i = 0; i < n; ++i)
        for (Id d = 1; d <= length && text[i + d - 1]; ++d)
          visit.add(i, d);
      visit.drain_pairs();
      visit.drain_triples();
      start += n;
      if (start == size || start % (32 * block_size) == 0)
        std::cout << start << " positions\n" << std::flush;
    }
  }
  Evidence record(Opening visible, Id y) const {
    Evidence result{};
    ask(visible, y, [&](Key x, Id cell) {
      auto &s = slots[location(x, first(x))];
      if (!s.key.a)
        throw std::runtime_error("Unobserved request");
      auto &v = counts[s.number];
      auto all = std::accumulate(v.begin(), v.end(), Wide(0));
      if (x.b) {
        result.seen.joint[cell] = v[cell];
        result.moved.joint[cell] = v[(cell + pairs / 2) % pairs];
        result.all_triples[cell] = all;
      } else {
        result.seen.single[cell] = v[cell];
        result.moved.single[cell] = v[(cell + length / 2) % length];
        result.all_pairs[cell] = all;
      }
    });
    return result;
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4, "Expected training text, requests and output");
  Requests q(argv[2]);
  Table table(questions(q));
  table.scan(argv[1]);
  Binary output(argv[3]);
  for (const auto &f : q.frames.view())
    for (Id i = f.begin; i < f.begin + f.n; ++i)
      output.add(table.record(f.visible, q.options[i].mass));
  output.close();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
