// Observe requested signed cells of M, keeping each earliest occurrence.
// Lookup keys are the two exact uint32 Mass IDs. Hashing only selects a slot.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

using Id = std::uint32_t;
using Key = std::uint64_t;
using Mask = std::uint16_t;
using Path = std::filesystem::path;
constexpr Id none = std::numeric_limits<Id>::max();
constexpr Id chunk = 4'194'304;
constexpr Id halo = 5;
static_assert(std::endian::native == std::endian::little);

void require(bool condition, const char *message) {
  if (!condition)
    throw std::runtime_error(message);
}

template <typename T> std::vector<T> read(const Path &path) {
  auto bytes = std::filesystem::file_size(path);
  require(bytes % sizeof(T) == 0, "Short table");
  std::vector<T> data(bytes / sizeof(T));
  std::ifstream source(path, std::ios::binary);
  require(bool(source.read(reinterpret_cast<char *>(data.data()), bytes)),
          "Could not read table");
  return data;
}

template <typename T> void write(const Path &path, const std::vector<T> &data) {
  std::ofstream out(path, std::ios::binary);
  out.write(reinterpret_cast<const char *>(data.data()),
            data.size() * sizeof(T));
  out.close();
  require(bool(out), "Could not save table");
}

struct Cut {
  Id request, row, page, sparse;
  std::array<Id, 5> left;
};
struct Exchange {
  Id k, i, j, sparse;
};
using Answer = std::array<Id, 6>;
using Cells = std::array<Mask, 15>;
static_assert(sizeof(Cut) == 36 && sizeof(Exchange) == 16 &&
              sizeof(Answer) == 24 && sizeof(Cells) == 30);

bool full(const Answer &a) { return a.back() != 0 && a.front() != none; }

template <class F> void inside(const Answer &a, F visit) {
  for (Id i = 0; i < 5; ++i)
    for (Id j = i + 1; j <= 5; ++j)
      visit(a[i], a[j]);
}

template <class F> void across(const Cut &cut, const Answer &a, F visit) {
  for (Id i = 0; i < 5; ++i)
    for (Id j = 0; j <= i; ++j)
      visit(cut.left[i], a[j]);
}

Key key(Id a, Id b) { return (Key(std::min(a, b)) << 32) | std::max(a, b); }

struct Questions {
  std::vector<Cut> cuts;
  std::vector<Exchange> exchanges;
  std::vector<std::string> names;
  std::vector<std::vector<Answer>> answers;

  Questions(const Path &dir, int n, char **list)
      : cuts(read<Cut>(dir / "cuts")),
        exchanges(read<Exchange>(dir / "exchanges")), names(list, list + n) {
    require(names.front() == "author", "Need original assignment first");
    for (auto &name : names) {
      answers.push_back(read<Answer>(dir / name));
      require(answers.back().size() == cuts.size(), "Wrong answer count");
    }
    for (auto x : exchanges)
      require(x.i < cuts.size() && x.j < cuts.size() && x.j != x.i,
              "Invalid exchange");
  }

  std::vector<Key> pairs() const {
    std::vector<Key> keys;
    keys.reserve(30 * names.size() * (cuts.size() + exchanges.size()));
    auto add = [&](Id a, Id b) {
      require(a && b && a != none && b != none, "Expected real Masses");
      keys.push_back(key(a, b));
    };
    for (auto &replies : answers) {
      for (Id i = 0; i < cuts.size(); ++i) {
        auto &a = replies[i];
        if (full(a)) {
          inside(a, add);
          across(cuts[i], a, add);
        }
      }
      for (auto x : exchanges)
        if (full(replies[x.i]) && full(replies[x.j])) {
          across(cuts[x.i], replies[x.j], add);
          across(cuts[x.j], replies[x.i], add);
        }
    }
    std::sort(keys.begin(), keys.end());
    auto end = std::unique(keys.begin(), keys.end());
    return {keys.begin(), end};
  }
};

// For small then large Mass ID, bits 0..4 record +1..+5 and 5..9 the
// reverse direction. For identical Masses a witness supports both signs.
struct Witnesses {
  Key pair;
  std::array<Id, 10> first;
};
static_assert(sizeof(Witnesses) == 48);

struct Slot {
  Key pair = 0;
  Id row = 0;
  Mask observed = 0;
};

class Matrix {
  std::vector<Slot> slots;
  std::size_t last;
  std::vector<Witnesses> records;

  std::size_t home(Key pair) const {
    pair ^= pair >> 27;
    pair *= 0x9e3779b185ebca87ULL;
    return (pair ^ (pair >> 32)) & last;
  }

  std::size_t find(Key pair, std::size_t i) const {
    while (slots[i].pair && slots[i].pair != pair)
      i = (i + 1) & last;
    return i;
  }

public:
  explicit Matrix(const std::vector<Key> &keys)
      : slots(std::bit_ceil(2 * keys.size())), last(slots.size() - 1),
        records(keys.size()) {
    require(keys.size() < none, "Too many requested pairs");
    for (Id i = 0; i < keys.size(); ++i) {
      auto pair = keys[i];
      records[i].pair = pair;
      slots[find(pair, home(pair))] = Slot{pair, i, 0};
    }
    std::cout << "distinct pairs " << keys.size() << std::endl;
  }

  void visit(const Id *data, Id n, Id offset) {
    // Prefetch a small batch of candidates to overlap memory reads. Process
    // the batches, and every candidate in each batch, in position order.
    struct Probe {
      Key pair;
      std::size_t slot;
      Id pos, cell;
    };
    std::array<Probe, 64> batch;
    Id count = 0;
    auto apply = [&] {
      for (Id i = 0; i < count; ++i) {
        const auto &p = batch[i];
        Slot &s = slots[find(p.pair, p.slot)];
        Mask bit = 1u << p.cell;
        if (s.pair && !(s.observed & bit)) {
          s.observed |= bit;
          records[s.row].first[p.cell] = p.pos;
        }
      }
      count = 0;
    };
    for (Id i = 0; i < n; ++i) {
      Id a = data[i];
      if (!a)
        continue;
      for (Id d = 1; d <= halo && data[i + d]; ++d) {
        Id b = data[i + d];
        Key pair = key(a, b);
        std::size_t slot = home(pair);
        __builtin_prefetch(&slots[slot]);
        batch[count++] = {pair, slot, offset + i, d - 1 + 5 * (a > b)};
        if (count == batch.size())
          apply();
      }
    }
    apply();
  }

  void scan(const Path &source) {
    auto bytes = std::filesystem::file_size(source);
    require(bytes % sizeof(Id) == 0 && bytes / sizeof(Id) < none,
            "Invalid training size");
    Id size = bytes / sizeof(Id);
    std::ifstream stream(source, std::ios::binary);
    std::vector<Id> text(chunk + halo);
    for (Id lo = 0; lo < size;) {
      Id n = std::min(chunk, size - lo);
      Id total = std::min(n + halo, size - lo);
      stream.seekg(std::uint64_t(lo) * sizeof(Id));
      require(bool(stream.read(reinterpret_cast<char *>(text.data()),
                               total * sizeof(Id))),
              "Short training text");
      std::fill(text.begin() + total, text.begin() + n + halo, 0);
      visit(text.data(), n, lo);
      lo += n;
      if (lo % (32 * chunk) == 0 || lo == size)
        std::cerr << lo << " training positions\n";
    }
  }

  Mask cell(Id a, Id b) const {
    Key pair = key(a, b);
    auto &s = slots[find(pair, home(pair))];
    require(s.pair == pair, "Unrequested query");
    Mask m = s.observed;
    if (a == b)
      return m | (m << 5);
    if (a > b)
      return (m >> 5) | ((m & 31) << 5);
    return m;
  }

  void save(const Path &dir) const { write(dir / "witnesses", records); }
};

void observe(const Matrix &m, const Questions &q, const Path &dir) {
  for (Id j = 0; j < q.names.size(); ++j) {
    std::vector<Cells> cells(2 * q.cuts.size());
    auto &responses = q.answers[j];
    for (Id i = 0; i < q.cuts.size(); ++i)
      if (full(responses[i])) {
        Id p = 0;
        inside(responses[i],
               [&](Id a, Id b) { cells[2 * i][p++] = m.cell(a, b); });
        p = 0;
        across(q.cuts[i], responses[i],
               [&](Id a, Id b) { cells[2 * i + 1][p++] = m.cell(a, b); });
      }
    write(dir / (q.names[j] + ".cells"), cells);
    cells.assign(2 * q.exchanges.size(), Cells{});
    for (Id i = 0; i < q.exchanges.size(); ++i) {
      auto x = q.exchanges[i];
      if (full(responses[x.i]) && full(responses[x.j])) {
        Id p = 0;
        across(q.cuts[x.i], responses[x.j],
               [&](Id a, Id b) { cells[2 * i][p++] = m.cell(a, b); });
        p = 0;
        across(q.cuts[x.j], responses[x.i],
               [&](Id a, Id b) { cells[2 * i + 1][p++] = m.cell(a, b); });
      }
    }
    write(dir / (q.names[j] + ".exchanges"), cells);
  }
}

int main(int argc, char **argv) try {
  require(argc >= 4, "Usage: observe TRAIN-TEXT WORKDIR author [WRITER...]");
  Path dir = argv[2];
  Questions q(dir, argc - 3, argv + 3);
  Matrix m(q.pairs());
  m.scan(argv[1]);
  m.save(dir);
  observe(m, q, dir);
  return 0;
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
