// Lookup after all individual Entity questions have been certified forced.
// Only the ranks of distances incident on the same Entity will be compared.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <sys/resource.h>
#include <vector>

using U = uint32_t;
using W = uint64_t;
using Clock = std::chrono::steady_clock;
using Bytes = std::vector<uint8_t>;
static_assert(std::endian::native == std::endian::little);
constexpr U queries = 65536, blocks = 24;
struct Q {
  U p, a, b;
};

W triangle(W a, W b, bool diagonal) {
  W hi = std::max(a, b);
  return hi * (hi - 1 + diagonal * 2) / 2 + std::min(a, b);
}

struct Source {
  // A synthetic record consists of all adjacent comparisons in each
  // subject's order, with equal levels represented by ties. The same levels
  // realize every decision. We generate the levels, not the decision file.
  U n, classes;
  std::vector<U> levels;
  std::vector<uint16_t> group;
  Source(U n, U classes, bool ties, std::mt19937 &gen)
      : n(n), classes(classes) {
    bool compressed = n != classes;
    levels.resize(W(classes) * (classes - 1 + 2 * compressed) / 2);
    std::iota(levels.begin(), levels.end(), 0);
    std::shuffle(levels.begin(), levels.end(), gen);
    if (ties)
      for (U &x : levels)
        x %= 256;
    if (compressed) {
      group.resize(n);
      for (U i = 0; i < n; ++i)
        group[i] = i % classes;
      std::shuffle(group.begin(), group.end(), gen);
    }
  }
  U level(U a, U b) const {
    if (group.empty())
      return levels[triangle(a, b, false)];
    return levels[triangle(group[a], group[b], true)];
  }
};

// Each tested cell fits within 39 bits, including the million-Entity bound.
// Eight guard bytes after each table allow unaligned reads at the end.
struct Table {
  U n, bits;
  bool local;
  std::vector<uint16_t> group;
  Bytes data;
  W slot(U a, U b) const {
    bool diagonal = !group.empty();
    if (!local)
      return triangle(a, b, diagonal);
    return W(a) * (n - 1 + diagonal) + b - (!diagonal && b > a);
  }

  void put(W i, W v) {
    if (i * bits / 8 + 8 > data.size())
      throw std::runtime_error("write overflow");
    if (v >= (W(1) << bits))
      throw std::runtime_error("narrow cell");
    W off = i * bits, word;
    std::memcpy(&word, &data[off / 8], 8);
    word |= v << (off % 8);
    std::memcpy(&data[off / 8], &word, 8);
  }
  W get(W i) const {
    W off = i * bits, word;
    std::memcpy(&word, &data[off / 8], 8);
    return (word >> (off % 8)) & ((W(1) << bits) - 1);
  }
  Table(const Source &src, bool projected, bool local, U width)
      : n(projected ? src.classes : src.n), bits(width), local(local) {
    if (projected)
      group = src.group;
    W cells = W(n) * (n - 1 + (local ? 1 : 2) * projected) / (local ? 1 : 2);
    data.resize((cells * bits + 7) / 8 + 8);
    auto level = [&](U a, U b) {
      return projected ? src.levels[triangle(a, b, true)] : src.level(a, b);
    };
    if (!local) {
      for (U b = 0; b < n; ++b)
        for (U a = 0; a < b + projected; ++a)
          put(slot(a, b), level(a, b));
      return;
    }
    // Stable order between equal entries is immaterial. All ties share a rank.
    std::vector<std::pair<U, U>> row;
    for (U a = 0; a < n; ++a) {
      row.clear();
      for (U b = 0; b < n; ++b)
        if (projected || a != b)
          row.emplace_back(level(a, b), b);
      std::sort(row.begin(), row.end());
      U rank = 0, prev = row.front().first;
      for (auto [v, b] : row) {
        rank += v != prev;
        prev = v;
        put(slot(a, b), rank);
      }
    }
  }
  W bytes() const { return data.size() + 2 * group.size(); }
  template <typename T, bool Local, bool Project>
  void run(const std::vector<Q> &input, Bytes &output) const {
    for (U i = 0; i < input.size(); ++i) {
      auto [p, a, b] = input[i];
      if constexpr (Project) {
        p = group[p];
        a = group[a];
        b = group[b];
      }
      auto read = [&](U x) -> W {
        W k = Local ? W(p) * (n - 1 + Project) + x - (!Project && x > p)
                    : triangle(p, x, Project);
        if constexpr (std::is_same_v<T, void>)
          return get(k);
        else {
          T v;
          std::memcpy(&v, &data[k * sizeof(T)], sizeof(T));
          return v;
        }
      };
      W left = read(a), right = read(b);
      output[i] = 1U << ((left >= right) + (left > right));
    }
  }
  template <typename T>
  void answer(const std::vector<Q> &input, Bytes &output) const {
    if (group.empty()) {
      if (local)
        run<T, true, false>(input, output);
      else
        run<T, false, false>(input, output);
    } else {
      if (local)
        run<T, true, true>(input, output);
      else
        run<T, false, true>(input, output);
    }
  }
  void lookup(const std::vector<Q> &input, Bytes &output) const {
    switch (bits) {
    case 8:
      answer<uint8_t>(input, output);
      break;
    case 16:
      answer<uint16_t>(input, output);
      break;
    case 32:
      answer<U>(input, output);
      break;
    default:
      answer<void>(input, output);
    }
  }
};

void measure(const std::string &shape, U n, U classes, bool ties) {
  std::mt19937 gen(315238);
  Source src(n, classes, ties, gen);
  std::vector<Table> tables;
  std::vector<U> order;
  std::vector<std::string> methods;
  auto add = [&](std::string tag, bool projected, bool local, U bits) {
    methods.push_back(tag);
    order.push_back(tables.size());
    tables.emplace_back(src, projected, local, bits);
  };
  U tri_bits =
      std::bit_width(*std::max_element(src.levels.begin(), src.levels.end()));
  U row_bits = std::min<U>(tri_bits, std::bit_width(classes - 1));
  if (n <= 8192) {
    add("pairs", false, false, std::max(8u, std::bit_ceil(tri_bits)));
    add("rows", false, true, std::max(8u, std::bit_ceil(row_bits)));
    if (!std::has_single_bit(tri_bits))
      add("pairs_packed", false, false, tri_bits);
    if (row_bits > 8 && !std::has_single_bit(row_bits))
      add("rows_packed", false, true, row_bits);
  }
  if (n != classes) {
    add("class_pairs", true, false, tri_bits);
    add("class_rows", true, true, row_bits);
  }
  std::vector<Q> input(queries);
  Bytes oracle(queries), output(queries);
  std::uniform_int_distribution<U> pick(0, n - 1);
  for (int block = -1; block < int(blocks); ++block) {
    for (bool fixed : {false, true}) {
      U subject = pick(gen), equal = 0;
      for (U i = 0; i < queries; ++i) {
        Q &q = input[i];
        q.p = fixed ? subject : pick(gen);
        do {
          q.a = pick(gen);
        } while (q.a == q.p);
        do {
          q.b = pick(gen);
        } while (q.b == q.p || q.a == q.b);
        U l = src.level(q.p, q.a), r = src.level(q.p, q.b);
        oracle[i] = l < r ? 1 : l == r ? 2 : 4;
        equal += l == r;
      }
      std::shuffle(order.begin(), order.end(), gen);
      for (U id : order) {
        const auto &index = tables[id];
        auto start = Clock::now();
        index.lookup(input, output);
        auto ns = std::chrono::duration_cast<std::chrono::nanoseconds>(
                      Clock::now() - start)
                      .count();
        if (output != oracle)
          throw std::runtime_error("wrong answer");
        if (block >= 0)
          std::cout << shape << ',' << n << ',' << classes << ',' << block
                    << ',' << fixed << ',' << methods[id] << ',' << index.bits
                    << ',' << index.bytes() << ',' << queries << ',' << equal
                    << ',' << ns << '\n';
      }
    }
  }
  rusage r{};
  getrusage(RUSAGE_SELF, &r);
  std::cerr << shape << " peak KiB " << r.ru_maxrss << "\n";
}
int main() {
  std::cout << "shape,entities,classes,block,one_subject,method,bits,bytes,"
               "queries,ties,ns\n";
  measure("strict", 6119, 6119, false);
  measure("ties", 8192, 8192, true);
  measure("blocks", 8192, 128, false);
  measure("million", 1048576, 4096, false);
}
