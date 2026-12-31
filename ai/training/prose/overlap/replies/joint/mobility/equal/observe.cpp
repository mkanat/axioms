// Count the number of opportunities to observe another Mass before C,
// fixing one preceding Mass at its signed distance. Preserve the rank
// of both extreme occurrences of each requested three-position pattern.
#include "../../../../../position.hpp"
#include <iostream>
#include <vector>

namespace {
using prose::File;
using prose::Id;
using prose::Path;
using prose::Reply;
using prose::require;
using Key = std::array<Id, 3>;
using Double = std::uint64_t;
constexpr Id horizon = 5;

struct Entry {
  Key key{};
  Id value = 0;
};

class Lookup {
  std::vector<Entry> slots;
  Id mask;
  Id find(Key k, Id i) const {
    while (slots[i].value && slots[i].key != k)
      i = (i + 1) & mask;
    return i;
  }
  Id start(Key k) const {
    Double z = Double(k[0]) * 0x9e3779b185ebca87ULL +
               Double(k[1]) * 0xc2b2ae3d27d4eb4fULL +
               Double(k[2]) * 0x165667b19e3779f9ULL;
    return (z ^ (z >> 32)) & mask;
  }

public:
  explicit Lookup(size_t limit)
      : slots(std::bit_ceil(2 * limit + 1)), mask(slots.size() - 1) {}
  Id insert(Key key, Id next) {
    auto &entry = slots[find(key, start(key))];
    if (!entry.value)
      entry = {key, next};
    return entry.value;
  }
  Id prefetch(Key key) const {
    auto index = start(key);
    __builtin_prefetch(&slots[index]);
    return index;
  }
  Id read(Key key, Id index) const { return slots[find(key, index)].value; }
  Id read(Key key) const { return read(key, start(key)); }
};

struct Occurrence {
  Id count = 0, first = 0, last = 0, start = 0, stop = 0;
  void add(Id rank, Id position) {
    if (!count) {
      first = rank;
      start = position;
    }
    ++count;
    last = rank;
    stop = position;
  }
};
struct Measurement {
  Id opportunities;
  Occurrence observed;
};
static_assert(sizeof(Measurement) == 24);
using Available = std::array<Id, horizon>;
using Observed = std::array<Occurrence, horizon>;

class Study {
  Lookup pairs, triples;
  std::vector<Available> counts;
  std::vector<Observed> positions;
  std::vector<uint8_t> needed = std::vector<uint8_t>(1U << 20);

  void register_row(const Reply &row) {
    for (Id x : row)
      require(x && x != prose::missing, "Expected real Mass");
    Id c = row[5];
    for (Id g = 1; g <= horizon; ++g) {
      needed[c % needed.size()] |= 1U << g;
      Id parent = pairs.insert({row[5 - g], c, g}, counts.size());
      if (parent == counts.size())
        counts.emplace_back();
      for (Id j = 1; j <= horizon; ++j) {
        if (j == g)
          continue;
        Id child = triples.insert({parent, row[5 - j], 0}, positions.size());
        if (child == positions.size())
          positions.emplace_back();
      }
    }
  }

  void observe(Id parent, const Id *end, Id p, Id g, Id reach) {
    // All placements within the span must be real. For variable positions
    // before both fixed words this also checks the available left context.
    auto &available = counts[parent];
    for (Id d = g; d <= reach; ++d)
      ++available[d - 1];
    for (Id j = 1; j <= reach; ++j) {
      if (j == g)
        continue;
      Id child = triples.read({parent, *(end - j), 0});
      if (!child)
        continue;
      Id span = std::max(j, g);
      positions[child][j - 1].add(available[span - 1], p - span);
    }
  }

  void block(const Id *text, Id n, Id start) {
    struct Query {
      Key key;
      Id h, i, reach;
    };
    std::array<Query, 64> batch;
    Id size = 0;
    auto flush = [&] {
      for (Id j = 0; j < size; ++j) {
        auto &q = batch[j];
        Id parent = pairs.read(q.key, q.h);
        if (parent)
          observe(parent, text + q.i, start + q.i, q.key[2], q.reach);
      }
      size = 0;
    };
    for (Id i = 0; i < n; ++i) {
      auto end = text + i;
      Id c = *end;
      if (!c)
        continue;
      Id mask = needed[c % needed.size()];
      if (!mask)
        continue;
      Id reach = 0;
      while (reach < horizon && *(end - reach - 1))
        ++reach;
      for (Id g = 1; g <= reach; ++g) {
        if (!(mask & (1U << g)))
          continue;
        Key key{*(end - g), c, g};
        batch[size++] = {key, pairs.prefetch(key), i, reach};
        if (size == batch.size())
          flush();
      }
    }
    flush();
  }

  Measurement question(Id c, Id fixed, Id g, Id other, Id j) const {
    Id parent = pairs.read({fixed, c, g});
    Id child = triples.read({parent, other, 0});
    if (!parent || !child)
      throw std::runtime_error("Missing measurement");
    return {counts[parent][std::max(g, j) - 1], positions[child][j - 1]};
  }

public:
  explicit Study(const File<Reply> &input)
      : pairs(input.size() * 5), triples(input.size() * 20) {
    counts.reserve(input.size() * 5 + 1);
    positions.reserve(input.size() * 20 + 1);
    counts.emplace_back();
    positions.emplace_back();
    for (const auto &row : input.view())
      register_row(row);
    std::cout << "proposals " << input.size() << " pairs " << counts.size() - 1
              << " triples " << positions.size() - 1 << std::endl;
  }

  void scan(const Path &path, Id chunk) {
    auto bytes = std::filesystem::file_size(path);
    require(bytes >= 8 && bytes % 4 == 0 && bytes / 4 < prose::missing,
            "Invalid training size");
    require(chunk >= horizon && chunk <= 1U << 26, "Invalid scan block");
    Id size = bytes / 4;
    std::ifstream in(path, std::ios::binary);
    in.exceptions(std::ios::badbit | std::ios::failbit);
    std::vector<Id> data(chunk + horizon);
    Double next = 1U << 27;
    for (Id start = 0; start < size;) {
      Id n = std::min(chunk, size - start);
      in.read(reinterpret_cast<char *>(data.data() + horizon), n * sizeof(Id));
      if (!start)
        require(!data[horizon] && !data[horizon + 1],
                "Missing training sentinels");
      block(data.data() + horizon, n, start);
      start += n;
      if (start < size)
        std::copy_n(data.begin() + n, horizon, data.begin());
      if (start >= next || start == size) {
        std::cerr << start << " positions\n";
        next += 1U << 27;
      }
    }
  }
  void write(const File<Reply> &input, const Path &dest) const {
    prose::Binary output(dest);
    size_t n = 0;
    for (auto &row : input.view())
      for (Id x = 0; x < 4; ++x)
        for (Id y = x + 1; y < 5; ++y) {
          // X may move to any position before Y. Y may move to any
          // position between X and C. Include the old place each time.
          for (Id j = 6 - y; j <= horizon; ++j) {
            output.add(question(row[5], row[y], 5 - y, row[x], j));
            ++n;
          }
          for (Id j = 1; j < 5 - x; ++j) {
            output.add(question(row[5], row[x], 5 - x, row[y], j));
            ++n;
          }
        }
    require(n == 60 * input.size(), "Incorrect number of questions");
    output.close();
    std::cout << "records " << n << std::endl;
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4 || argc == 5,
          "Usage: observe TRAINING PROPOSALS OUTPUT [CHUNK]");
  File<Reply> input(argv[2]);
  require(input.size() <= 1000000, "Too many proposals");
  Study study(input);
  study.scan(argv[1], argc == 5 ? std::stoul(argv[4]) : 1U << 22);
  study.write(input, argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
