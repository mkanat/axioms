#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <span>
#include <stdexcept>
#include <string>
#include <vector>

using Id = uint32_t;
using D = uint64_t;
using Text = std::vector<Id>;
using Row = std::span<const Id>;
constexpr Id Width = 8;
constexpr Id Depth = Width + 1;
using Chain = std::array<Id, Depth>;
using Table = std::vector<Chain>;

template <class T> std::vector<T> read(const std::string &name) {
  std::ifstream f(name, std::ios::binary | std::ios::ate);
  auto size = f.tellg();
  if (!f || size < 0 || size % sizeof(T))
    throw std::runtime_error("Invalid file " + name);
  std::vector<T> data(size / sizeof(T));
  f.seekg(0);
  if (!f.read(reinterpret_cast<char *>(data.data()), size))
    throw std::runtime_error("Incomplete file " + name);
  return data;
}
template <class T>
void write(const std::string &name, const std::vector<T> &v) {
  std::ofstream f(name, std::ios::binary);
  f.write(reinterpret_cast<const char *>(v.data()), v.size() * sizeof(T));
  f.close();
  if (!f)
    throw std::runtime_error("Could not write " + name);
}

struct Location {
  Id page; // 1-based, zero reserved for an empty count
  Id row;  // global, 0-based across index parts
  bool lead;
};

// Keep paragraph edges intact while reading one block of the index at a time.
// Rows include one zero at either end, so [i-w] and [i+1] are always defined.
template <class Action> void training(int argc, char **argv, Action visit) {
  std::string root = argv[1];
  Text ends = read<Id>(root + "/ends");
  Id page = 1, line = 0;
  Text buffer(1u << 20), tokens{0};
  for (int k = 3; k < argc; k++) {
    Text map = read<Id>(root + "/map" + std::to_string(k - 3));
    std::ifstream f(std::string(argv[k]) + "/text", std::ios::binary);
    Id prefix[2];
    if (!f.read(reinterpret_cast<char *>(prefix), sizeof(prefix)) ||
        prefix[0] || prefix[1] || map.at(0))
      throw std::runtime_error("Bad position table");
    while (f) {
      f.read(reinterpret_cast<char *>(buffer.data()),
             buffer.size() * sizeof(Id));
      if (f.gcount() % sizeof(Id))
        throw std::runtime_error("Partial Mass ID");
      size_t n = f.gcount() / sizeof(Id);
      for (size_t j = 0; j < n; j++) {
        Id t = map.at(buffer[j]);
        tokens.push_back(t);
        if (t)
          continue;
        if (page > ends.size() || line >= ends[page - 1])
          throw std::runtime_error("Bad page offset");
        bool lead = line == (page == 1 ? 0 : ends[page - 2]);
        visit(Row(tokens), Location{page, line, lead});
        tokens.resize(1);
        line++;
        if (ends[page - 1] == line)
          page++;
        if (line % 10000000 == 0)
          std::cerr << line << " paragraphs\n";
      }
    }
    if (!f.eof() || tokens.size() != 1)
      throw std::runtime_error("Unterminated row");
    std::cerr << "Through part " << k - 3 << " with " << line
              << " paragraphs\n";
  }
  if (line != ends.back())
    throw std::runtime_error("Incomplete training input");
}

// Exact keys. A collision only extends the search for the indicated pair.
struct Branches {
  std::vector<D> keys;
  Text id;
  size_t mask;
  explicit Branches(size_t max_entries) {
    size_t n = std::bit_ceil(max_entries + max_entries / 2 + 1);
    keys.resize(n);
    id.resize(n);
    mask = n - 1;
  }
  Id &find(Id prefix, Id mass) {
    D k = (D(prefix) << 32) | mass;
    D h = k * 0x9e3779b185ebca87ULL;
    size_t at = (h ^ (h >> 32)) & mask;
    while (keys[at] && keys[at] != k)
      at = (at + 1) & mask;
    if (!keys[at])
      keys[at] = k;
    return id[at];
  }
  Id lookup(Id prefix, Id mass) const {
    D k = (D(prefix) << 32) | mass;
    D h = k * 0x9e3779b185ebca87ULL;
    size_t at = (h ^ (h >> 32)) & mask;
    while (keys[at] && keys[at] != k)
      at = (at + 1) & mask;
    return id[at];
  }
};

struct Paths {
  Text first;
  Branches more;
  Id ids = 0;
  Paths(Id max_mass, size_t entries) : first(max_mass + 1), more(entries) {}
  Id insert(Id prefix, Id w) {
    if (!w)
      throw std::runtime_error("Unexpected paragraph boundary");
    Id &slot = prefix ? more.find(prefix, w) : first.at(w);
    if (!slot)
      slot = ++ids;
    return slot;
  }
  Id get(Id prefix, Id w) const {
    if (!w)
      return 0;
    if (prefix)
      return more.lookup(prefix, w);
    return w < first.size() ? first[w] : 0;
  }
  Table index(Row tokens) {
    // For each sampled endpoint keep IDs for suffixes of length 1 to 9.
    Table nodes(tokens.size());
    for (Id i = 0; i < tokens.size(); i++) {
      Id u = tokens[i];
      if (!u)
        continue;
      nodes[i][0] = insert(0, u);
      for (Id d = 1; i && d < Depth && nodes[i - 1][d - 1]; d++)
        nodes[i][d] = insert(nodes[i - 1][d - 1], u);
    }
    return nodes;
  }
};

// Authoritative evidence for one contiguous Collection. Zero represents Start
// on the left and End on the right, always outside the spelling.
struct Cell {
  Id count = 0, pages = 0, last = 0, left = 0, right = 0, changes = 0;
  Id lead = 0, begin = 0, end = 0;
  void add(Id page, Id l, Id r) {
    if (!count) {
      left = l;
      right = r;
    } else {
      if (left != l)
        changes |= 1;
      if (right != r)
        changes |= 2;
    }
    count++;
    if (page != last) {
      pages++;
      last = page;
    }
  }
};
static_assert(sizeof(Cell) == 9 * sizeof(Id));
