// Common exact observations. Binary files are arrays of 32-bit unsigned fields.
#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

namespace edits {
using Id = std::uint32_t;
using Wide = std::uint64_t;
using Path = std::filesystem::path;
using Text = std::string_view;
using Sides = std::array<Id, 4>;
static_assert(std::endian::native == std::endian::little);
constexpr Id no = UINT32_MAX;

inline void check(bool ok, std::string what) {
  if (!ok)
    throw std::runtime_error(what);
}

inline std::vector<std::string> lines(Path path) {
  std::ifstream stream(path);
  std::string line;
  std::vector<std::string> out;
  while (std::getline(stream, line))
    out.push_back(line);
  check(stream.eof() && !out.empty() && out[0].empty(),
        "Bad or missing vocabulary " + path.string());
  return out;
}

template <class T> std::vector<T> read(Path path) {
  auto bytes = std::filesystem::file_size(path);
  check(bytes % sizeof(T) == 0, "Partial record " + path.string());
  std::vector<T> out(bytes / sizeof(T));
  std::ifstream in(path, std::ios::binary);
  if (bytes)
    in.read(reinterpret_cast<char *>(out.data()), bytes);
  check(bool(in), "Incomplete file " + path.string());
  return out;
}

class File {
  std::ofstream out;

public:
  explicit File(Path path) : out(path, std::ios::binary) {
    out.exceptions(std::ios::badbit | std::ios::failbit);
  }
  template <class T> void put(const T &obj) {
    static_assert(std::is_trivially_copyable_v<T>);
    out.write(reinterpret_cast<const char *>(&obj), sizeof(T));
  }
  void close() { out.close(); }
};

struct Edit {
  Id page, x, y;
  Sides sides;
  Id flags, line;
  auto pair() const { return std::pair(std::min(x, y), std::max(x, y)); }
};

constexpr Id fixed = 2, sole = 4, capitals = 8, several = 16, strict = 32,
             unequal = 64, lower = 128;
constexpr Id spellings = several | strict | unequal;

struct Arc {
  Id x, y, flags, pages, changes, forward, backward, single, stable, shifted,
      outer, inner, separated, lowercase, uppercase, first, second;
  Id from(Id word) const { return x == word ? forward : backward; }
  Id other(Id word) const { return x == word ? y : x; }
};

struct Pathway {
  Id x, y, flags, count, best, chain, reverse, before, after, strict_arms,
      mutual, via;
};

struct Sample {
  Id page;
  Sides sides;
};
struct Range {
  Id start, pages;
};

static_assert(sizeof(Edit) == 9 * 4 && sizeof(Arc) == 17 * 4 &&
              sizeof(Pathway) == 12 * 4);
static_assert(sizeof(Sample) == 5 * 4 && sizeof(Range) == 2 * 4);

template <class Each> void words(Text v, const Each &f) {
  while (!v.empty()) {
    auto n = v.find(' ');
    f(v.substr(0, n));
    if (n == Text::npos)
      break;
    v.remove_prefix(n + 1);
  }
}
} // namespace edits
