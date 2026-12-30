// Compare lookup of a single unordered pair in fixed, native-endian files.
#include "../../selection/gpu/search/index.cpp"
#include <array>
#include <bit>
#include <cassert>
#include <chrono>
#include <cstdio>
#include <fcntl.h>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
#include <sys/mman.h>
#include <unistd.h>

using Word = uint64_t;
using Clock = std::chrono::steady_clock;
constexpr U labels = 6119, copies = 164, n = labels * copies, slots = 1 << 23;
constexpr Word phi = 11400714819323198485ull;
constexpr U valueMask = (1 << 24) - 1;
struct Pair {
  U a, b, group;
};
static_assert(sizeof(Pair) == 12 && n < (1 << 20) &&
              std::endian::native == std::endian::little);
enum Layout { FLAT, CSR, DEGREE, PACKED, WIDE, BUCKETS };
const std::array<std::string, 6> names = {"flat",   "csr",  "degree",
                                          "packed", "wide", "buckets"};
using Pairs = std::vector<Pair>;

Pairs makePairs(bool hubs) {
  Pairs result;
  result.reserve(5 * n);
  if (hubs) {
    for (U b = 4; b < n; b++) {
      for (U a = 0; a < 4; a++)
        result.push_back({a, b, U(result.size() + 1)});
      result.push_back({b, b + 1 == n ? 4 : b + 1, U(result.size() + 1)});
    }
  } else {
    std::vector<int32_t> facts(4 * 34691);
    for (auto &x : facts)
      if (!(std::cin >> x))
        std::abort();
    Index g;
    if (!g.build(facts.data(), facts.size() / 4))
      std::abort();
    if (g.id.size() != 30206 || g.limit.size() != 27162)
      std::abort();
    for (U i = 0; i < copies; i++)
      for (auto [key, group] : g.id)
        result.push_back({U(key >> 32) + i * labels, U(key) + i * labels,
                          group + i * 27161});
  }
  return result;
}

V rankByDegree(const Pairs &pairs) {
  V degree(n), order(n), rank(n);
  for (auto p : pairs) {
    degree[p.a]++;
    degree[p.b]++;
  }
  std::iota(order.begin(), order.end(), 0);
  std::sort(order.begin(), order.end(), [&](U a, U b) {
    return degree[a] == degree[b] ? a < b : degree[a] < degree[b];
  });
  for (U i = 0; i < n; i++)
    rank[order[i]] = i;
  return rank;
}

Word key(U a, U b) { return (Word(a) << 20) | b; }
Word wideKey(U a, U b) { return (Word(a) << 32) | b; }
U bucket(Word k) { return (k * phi) >> 41; }

constexpr U bins = 1 << 20;
// The odd multiplier permutes all 52-bit keys. Keep the top 20 bits as
// a row number. The remaining 32 bits identify the exact key within it.
Word permute(U a, U b) {
  return (((Word(a) << 26) | b) * phi) & ((Word(1) << 52) - 1);
}
struct Builder {
  V offsets;
  std::vector<Word> data;
  Pairs wide;
  void build(Layout layout, const Pairs &pairs) {
    if (layout == CSR || layout == DEGREE || layout == BUCKETS) {
      V rank;
      if (layout == DEGREE)
        rank = rankByDegree(pairs);
      auto map = [&](Pair p) {
        if (layout == DEGREE) {
          p.a = rank[p.a];
          p.b = rank[p.b];
        }
        if (p.a > p.b)
          std::swap(p.a, p.b);
        if (layout == BUCKETS) {
          Word k = permute(p.a, p.b);
          p.a = k >> 32;
          p.b = U(k);
        }
        return p;
      };
      U rows = layout == BUCKETS ? bins : n;
      offsets.resize(rows + 1);
      for (auto p : pairs)
        ++offsets[map(p).a + 1];
      std::partial_sum(offsets.begin(), offsets.end(), offsets.begin());
      V pos = offsets;
      data.resize(pairs.size());
      for (auto src : pairs) {
        Pair p = map(src);
        data[pos[p.a]++] = wideKey(p.b, p.group);
      }
      for (U i = 0; i < rows; i++)
        std::sort(data.begin() + offsets[i], data.begin() + offsets[i + 1]);
      return;
    }
    if (layout == FLAT)
      data.reserve(pairs.size());
    if (layout == PACKED)
      data.resize(slots);
    if (layout == WIDE)
      wide.resize(slots);
    for (auto p : pairs) {
      if (p.a > p.b)
        std::swap(p.a, p.b);
      if (layout == WIDE) {
        U i = bucket(wideKey(p.a, p.b));
        while (wide[i].group)
          i = (i + 1) & (slots - 1);
        wide[i] = p;
      } else {
        Word k = key(p.a, p.b), v = (k << 24) | p.group;
        if (layout == FLAT)
          data.push_back(v);
        else {
          U i = bucket(k);
          while (data[i])
            i = (i + 1) & (slots - 1);
          data[i] = v;
        }
      }
    }
    if (layout == FLAT)
      std::sort(data.begin(), data.end());
  }
  void save(const std::string &name) {
    std::ofstream file(name, std::ios::binary);
    // Align the 64-bit payload after the offsets.
    if (!offsets.empty())
      offsets.push_back(0);
    if (!offsets.empty())
      file.write((const char *)offsets.data(), offsets.size() * 4);
    if (!data.empty())
      file.write((const char *)data.data(), data.size() * 8);
    if (!wide.empty())
      file.write((const char *)wide.data(), wide.size() * 12);
    file.close();
    if (!file)
      std::abort();
  }
};

struct Reader {
  int fd;
  size_t bytes;
  const Word *data;
  explicit Reader(const std::string &name) {
    fd = open(name.c_str(), O_RDONLY);
    if (fd < 0)
      std::abort();
    bytes = lseek(fd, 0, SEEK_END);
    data = (const Word *)mmap(nullptr, bytes, PROT_READ, MAP_PRIVATE, fd, 0);
    if (data == MAP_FAILED)
      std::abort();
  }
  ~Reader() {
    munmap((void *)data, bytes);
    close(fd);
  }
  U lookup(Layout layout, U a, U b) const {
    if (a > b)
      std::swap(a, b);
    if (layout == CSR || layout == DEGREE || layout == BUCKETS) {
      const auto *offsets = (const U *)data;
      U rows = n;
      if (layout == BUCKETS) {
        Word k = permute(a, b);
        a = k >> 32;
        b = U(k);
        rows = bins;
      }
      const auto *entries = data + (rows + 2) / 2;
      const auto *end = entries + offsets[a + 1];
      const auto *pos =
          std::lower_bound(entries + offsets[a], end, wideKey(b, 0));
      return pos != end && (*pos >> 32) == b ? U(*pos) : 0;
    }
    if (layout == WIDE) {
      const auto *table = (const Pair *)data;
      U i = bucket(wideKey(a, b));
      while (table[i].group) {
        if (table[i].a == a && table[i].b == b)
          return table[i].group;
        i = (i + 1) & (slots - 1);
      }
      return 0;
    }
    Word k = key(a, b);
    if (layout == FLAT) {
      auto *end = data + bytes / 8;
      auto *pos = std::lower_bound(data, end, k << 24);
      return pos != end && (*pos >> 24) == k ? *pos & valueMask : 0;
    }
    U i = bucket(k);
    while (data[i]) {
      if ((data[i] >> 24) == k)
        return data[i] & valueMask;
      i = (i + 1) & (slots - 1);
    }
    return 0;
  }
};

struct Query {
  Pair raw;
  U x, y;
};
long ns(Clock::time_point from) {
  return std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now() -
                                                              from)
      .count();
}

int main(int argc, char **argv) {
  if (argc != 2)
    return 1;
  const bool hubs = std::string(argv[1]) == "hubs";
  std::mt19937 gen(hubs ? 7266 : 2139);
  auto pairs = makePairs(hubs);
  if (pairs.size() >= slots || pairs.size() > valueMask)
    return 2;
  std::shuffle(pairs.begin(), pairs.end(), gen);
  auto rank = rankByDegree(pairs);
  std::array<Layout, 6> methods{FLAT, CSR, DEGREE, PACKED, WIDE, BUCKETS};
  std::cout << "phase,block,method,bytes,build_ns,first_ns,hits_ns,misses_ns\n";
  // Save just one copy of each layout. The build timer excludes file I/O.
  for (int block = -1; block < 6; block++) {
    std::shuffle(methods.begin(), methods.end(), gen);
    for (auto layout : methods) {
      auto t = Clock::now();
      Builder b;
      b.build(layout, pairs);
      long build = ns(t);
      if (block == -1)
        b.save(names[layout]);
      else
        std::cout << "build," << block << "," << names[layout] << ","
                  << 4 * b.offsets.size() + 8 * b.data.size() +
                         12 * b.wide.size() + (b.offsets.empty() ? 0 : 4)
                  << "," << build << ",,,\n";
    }
  }
  // Exhaustive hit check. Shuffle pair orientation again during timings.
  for (auto layout : methods) {
    Reader file(names[layout]);
    for (auto p : pairs) {
      if (layout == DEGREE) {
        p.a = rank[p.a];
        p.b = rank[p.b];
      }
      if (file.lookup(layout, p.b, p.a) != p.group)
        std::abort();
    }
  }
  std::ofstream python("questions", std::ios::binary);
  constexpr U batch = 32768;
  std::vector<Query> qs(batch * 2);
  V output(batch * 2);
  for (int block = -1; block < 40; block++) {
    for (U i = 0; i < qs.size(); i++) {
      Pair p = pairs[gen() % pairs.size()];
      if (i >= batch) {
        do {
          p = {U(gen() % n), U(gen() % n), 0};
        } while (hubs ? (p.a < 4 || p.b < 4 ||
                         std::abs(int(p.a) - int(p.b)) <= 1 ||
                         std::abs(int(p.a) - int(p.b)) == int(n) - 5)
                      : p.a / labels == p.b / labels);
      }
      if (gen() % 2)
        std::swap(p.a, p.b);
      qs[i] = {p, rank[p.a], rank[p.b]};
    }
    static_assert(sizeof(Query) == 20);
    for (U i : {0U, batch})
      python.write((const char *)&qs[i], 4096 * sizeof(Query));
    std::shuffle(methods.begin(), methods.end(), gen);
    for (auto layout : methods) {
      auto lookup = [&](const Reader &file, const Query &q) {
        return layout == DEGREE ? file.lookup(layout, q.x, q.y)
                                : file.lookup(layout, q.raw.a, q.raw.b);
      };
      auto t = Clock::now();
      Reader file(names[layout]);
      U v = lookup(file, qs.front());
      long first = ns(t);
      if (v != qs.front().raw.group)
        std::abort();
      // Touch all pages before measuring repeated lookups.
      Word checksum = 0;
      const volatile unsigned char *pages =
          (const volatile unsigned char *)file.data;
      for (size_t i = 0; i < file.bytes; i += 4096)
        checksum += pages[i];
      if (!checksum)
        std::abort();
      std::array<long, 2> elapsed;
      for (U j = 0; j < 2; j++) {
        U type = (j + (block & 1)) % 2;
        auto start = Clock::now();
        for (U i = type * batch; i < (type + 1) * batch; i++)
          output[i] = lookup(file, qs[i]);
        elapsed[type] = ns(start);
      }
      for (U i = 0; i < qs.size(); i++)
        if (output[i] != qs[i].raw.group)
          std::abort();
      if (block >= 0)
        std::cout << "read," << block << "," << names[layout] << ","
                  << file.bytes << ",," << first << "," << elapsed[0] << ","
                  << elapsed[1] << "\n";
    }
  }
  python.close();
  if (!python)
    return 3;
}
