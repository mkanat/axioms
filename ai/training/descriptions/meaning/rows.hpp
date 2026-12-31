// Numbered Masses in one earlier paragraph and a short description.
// No row labels, article identities or dictionary entries occur in these files.
#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <span>
#include <stdexcept>
#include <string>
#include <tuple>
#include <unordered_map>
#include <vector>

namespace roles {
using Id = uint32_t;
using Cells = std::span<const Id>;
using Path = std::filesystem::path;
constexpr Id limit = 3;
constexpr Id reach = 4;
constexpr Id buckets = 64;
constexpr Id none = UINT32_MAX;
using Phrase = std::array<Id, limit>;
static_assert(std::endian::native == std::endian::little);
inline void require(bool yes, const std::string &reason) {
  if (!yes)
    throw std::runtime_error(reason);
}

inline Id width(const Phrase &p) { return p[2] ? 3 : p[1] ? 2 : p[0] ? 1 : 0; }
inline Phrase part(Cells words, Id i, Id n) {
  if (i + n > words.size() || !n || n > limit)
    throw std::out_of_range("Invalid phrase");
  Phrase a{};
  std::copy_n(words.begin() + i, n, a.begin());
  return a;
}
struct Hash {
  size_t operator()(const Phrase &a) const {
    size_t k = a[0];
    k = k * 1000003 + a[1];
    k = k * 1000003 + a[2];
    return (k * 11400714819323198485ull) >> 12;
  }
};
template <typename V> using Dictionary = std::unordered_map<Phrase, V, Hash>;

inline Id group(Id page) {
  // A is 2/5 of the articles. B and C each have a fifth.
  // Reserve the final fifth for trying the inferred partners in other rows.
  constexpr std::array<Id, 5> groups{0, 0, 1, 2, 3};
  return groups[page % 5];
}
struct Rows {
  std::ifstream flow;
  std::vector<uint8_t> letters;
  std::vector<Id> page;
  Cells x, y;
  Id n = 0;
  explicit Rows(const Path &dir)
      : flow(dir / "rows", std::ios::binary),
        letters(std::filesystem::file_size(dir / "letters")) {
    require(!!flow, "Missing rows");
    std::ifstream input(dir / "letters", std::ios::binary);
    input.read(reinterpret_cast<char *>(letters.data()), letters.size());
    require(!!input && !letters.empty() && !letters[0], "Missing letters");
  }
  bool next() {
    Id sizes[2];
    if (!flow.read(reinterpret_cast<char *>(&sizes), sizeof sizes)) {
      require(flow.eof() && !flow.gcount(), "Incomplete row");
      return false;
    }
    if (sizes[0] > 10000000 || sizes[1] > 10000000)
      throw std::runtime_error("Unexpected row length");
    page.resize(sizes[0] + sizes[1]);
    if (!flow.read(reinterpret_cast<char *>(page.data()),
                   page.size() * sizeof(Id)))
      throw std::runtime_error("Truncated row");
    x = Cells(page).first(sizes[0]);
    y = Cells(page).subspan(sizes[0]);
    ++n;
    return true;
  }
  Id ordinal() const { return n - 1; }
  bool paired() const {
    return x.size() && y.size() && x.size() <= 2048 && y.size() <= 64;
  }
};
struct Words {
  std::vector<std::string> names;
  explicit Words(const Path &dir) {
    std::ifstream f(dir / "words");
    std::string s;
    while (std::getline(f, s))
      names.push_back(s);
    require(f.eof() && !names.empty() && names[0].empty(),
            "Missing vocabulary");
  }
  std::string show(const Phrase &a) const {
    std::string s;
    for (Id w : a)
      if (w) {
        if (!s.empty())
          s += ' ';
        s += names.at(w);
      }
    return s;
  }
};
template <typename T> std::vector<T> read(const Path &path) {
  static_assert(std::is_trivially_copyable_v<T>);
  auto bytes = std::filesystem::file_size(path);
  require(bytes % sizeof(T) == 0, "Incomplete record " + path.string());
  std::vector<T> a(bytes / sizeof(T));
  std::ifstream f(path, std::ios::binary);
  f.read(reinterpret_cast<char *>(a.data()), bytes);
  require(!!f, "Could not read " + path.string());
  return a;
}
template <typename T> void append(std::ofstream &f, const T &r) {
  static_assert(std::is_trivially_copyable_v<T>);
  if (!f.write(reinterpret_cast<const char *>(&r), sizeof(T)))
    throw std::runtime_error("Record write failed");
}
struct Link {
  Phrase x, y;
  auto operator<=>(const Link &) const = default;
};
struct Elected {
  Link pair;
  Id pages, origins, maximum, shape;
};
struct Hit {
  Link pair;
  Id page, anchor, shape;
  auto operator<=>(const Hit &) const = default;
};
constexpr Id shapes = reach * 4;
inline Id offset(int dx, int dy) {
  if (!dx || std::abs(dx) > int(reach) || std::abs(dy) != 1)
    throw std::out_of_range("Invalid displacement");
  return (dx < 0 ? 0 : reach) + (dy < 0 ? 0 : 2 * reach) + std::abs(dx) - 1;
}
inline int prose(Id k) {
  return int(1 + k % reach) * ((k / reach) % 2 ? 1 : -1);
}
inline int short_row(Id k) { return k < 2 * reach ? -1 : 1; }
inline Path file(const Path &dir, Id pass, Id b) {
  return dir / ("hits" + std::to_string(pass) + "." + std::to_string(b));
}
} // namespace roles
