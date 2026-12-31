// Keep the first single-paragraph witness for every requested three-Mass
// Collection. Unspecified positions in the interval are free, including
// repeats.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

using Id = std::uint32_t;
using Wide = std::uint64_t;
using Path = std::filesystem::path;
using Words = std::vector<Id>;
using Trio = std::array<Id, 3>;
constexpr Id chunk = 4'194'304;
constexpr Id limit = 5;
static_assert(std::endian::native == std::endian::little);

void check(bool ok) {
  if (!ok)
    throw std::runtime_error("Invalid input or incomplete I/O");
}

std::size_t count(const Path &file) {
  auto bytes = std::filesystem::file_size(file);
  check(bytes % sizeof(Id) == 0 &&
        bytes / sizeof(Id) < std::numeric_limits<Id>::max());
  return bytes / sizeof(Id);
}

Words read(const Path &file) {
  Words words(count(file));
  std::ifstream f(file, std::ios::binary);
  check(bool(f.read(reinterpret_cast<char *>(words.data()),
                    words.size() * sizeof(Id))));
  return words;
}

template <class T> void save(const Path &file, const std::vector<T> &items) {
  std::ofstream f(file, std::ios::binary);
  f.write(reinterpret_cast<const char *>(items.data()),
          items.size() * sizeof(T));
  f.close();
  check(bool(f));
}

// These are the ten ordered choices (m, d) with 0 < m < d <= 5.
Id shape(Id m, Id d) { return (d - 1) * (d - 2) / 2 + m - 1; }

template <Id n, class F> void each(const Id *q, F visit) {
  for (Id i = 0; i + 2 < n; ++i)
    for (Id j = i + 1; j + 1 < n; ++j)
      for (Id k = j + 1; k < n && k - i <= limit; ++k)
        if (n == 6 || (i < 5 && k >= 5))
          visit(Trio{q[i], q[j], q[k]}, shape(j - i, k - i));
}

std::vector<Trio> questions(const Words &orders, const Words &cross) {
  check(orders.size() % 6 == 0 && cross.size() % 10 == 0);
  std::vector<Trio> keys;
  keys.reserve(20 * (orders.size() / 6) + 40 * (cross.size() / 10));
  auto keep = [&](Trio q, Id) {
    check(q[0] && q[1] && q[2]);
    keys.push_back(q);
  };
  for (std::size_t i = 0; i < orders.size(); i += 6)
    each<6>(orders.data() + i, keep);
  for (std::size_t i = 0; i < cross.size(); i += 10)
    each<10>(cross.data() + i, keep);
  std::sort(keys.begin(), keys.end());
  auto end = std::unique(keys.begin(), keys.end());
  return {keys.begin(), end};
}

struct Record {
  Trio key;
  std::array<Id, 10> first;
};
struct Slot {
  Trio key{};
  Id row = 0;
};
static_assert(sizeof(Record) == 52);

class Matrix {
  std::vector<Slot> slots;
  Id last;
  std::vector<Record> records;

  Id home(Trio key) const {
    Wide x = key[0] * 0x9e3779b185ebca87ULL + key[1] * 0xc2b2ae3d27d4eb4fULL;
    x ^= key[2] * 0x165667b19e3779f9ULL;
    return (x ^ (x >> 32)) & last;
  }

  const Slot &lookup(Trio q, Id i) const {
    while (slots[i].key[0] && slots[i].key != q)
      i = (i + 1) & last;
    return slots[i];
  }

  void block(const Id *text, Id n, Id start) {
    struct Probe {
      Trio key;
      Id slot, position, cell;
    };
    std::array<Probe, 64> batch;
    Id used = 0;
    auto drain = [&] {
      for (Id i = 0; i < used; ++i) {
        const auto &p = batch[i];
        auto &slot = lookup(p.key, p.slot);
        if (slot.key[0]) {
          Id &first = records[slot.row].first[p.cell];
          if (!first)
            first = p.position;
        }
      }
      used = 0;
    };
    for (Id i = 0; i < n; ++i) {
      if (!text[i] || !text[i + 1])
        continue;
      Id cell = 0;
      for (Id d = 2; d <= limit && text[i + d]; ++d)
        for (Id m = 1; m < d; ++m) {
          Trio q{text[i], text[i + m], text[i + d]};
          Id slot = home(q);
          __builtin_prefetch(&slots[slot]);
          batch[used++] = {q, slot, start + i, cell++};
          if (used == batch.size())
            drain();
        }
    }
    drain();
  }

public:
  explicit Matrix(const std::vector<Trio> &keys)
      : slots(std::bit_ceil(keys.size() * 2)), last(slots.size() - 1),
        records(keys.size()) {
    std::cout << "ordered triples " << keys.size() << std::endl;
    for (Id i = 0; i < keys.size(); ++i) {
      Trio q = keys[i];
      Id slot = home(q);
      while (slots[slot].key[0])
        slot = (slot + 1) & last;
      slots[slot] = {q, i};
      records[i].key = q;
    }
  }

  void collect(const Path &training, const Path &work) {
    Id size = count(training);
    std::ifstream stream(training, std::ios::binary);
    Words text(chunk + limit);
    for (Id lo = 0; lo < size;) {
      Id n = std::min(size - lo, chunk);
      Id read = std::min(size - lo, n + limit);
      stream.seekg(Wide(lo) * sizeof(Id));
      check(bool(stream.read(reinterpret_cast<char *>(text.data()),
                             read * sizeof(Id))));
      std::fill(text.begin() + read, text.begin() + n + limit, 0);
      block(text.data(), n, lo);
      lo += n;
      if (lo % (32 * chunk) == 0 || lo == size)
        std::cerr << lo << " positions\n";
    }
    save(work / "witnesses", records);
  }

  template <Id n, typename T>
  void report(const Words &words, const Path &file) const {
    std::vector<T> bits;
    bits.reserve(words.size() / n);
    for (std::size_t i = 0; i < words.size(); i += n) {
      Id target = 0;
      T mask = 0;
      each<n>(words.data() + i, [&](Trio key, Id cell) {
        auto &slot = lookup(key, home(key));
        check(slot.key == key);
        if (records[slot.row].first[cell])
          mask |= T(1) << target;
        ++target;
      });
      check(target == (n == 6 ? 20 : 40));
      bits.push_back(mask);
    }
    save(file, bits);
  }
};

int main(int argc, char **argv) try {
  check(argc == 3);
  Path work = argv[2];
  Words orders = read(work / "orders");
  Words cross = read(work / "cross");
  Matrix table(questions(orders, cross));
  table.collect(argv[1], work);
  table.report<6, Id>(orders, work / "orders.cells");
  table.report<10, Wide>(cross, work / "cross.cells");
  return 0;
} catch (const std::exception &error) {
  std::cerr << error.what() << '\n';
  return 1;
}
