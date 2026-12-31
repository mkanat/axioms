#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <span>
#include <stdexcept>
#include <string>
#include <vector>

namespace fs = std::filesystem;
using Id = uint32_t;
using Total = uint64_t;
using Line = std::span<const Id>;
using Text = std::vector<Id>;

struct Frequency {
  Id tokens = 0, pages = 0;
};
static_assert(sizeof(Frequency) == 8);

template <class T> std::vector<T> load(const fs::path &p) {
  auto size = fs::file_size(p);
  if (size % sizeof(T))
    throw std::runtime_error("Incomplete " + p.string());
  std::vector<T> a(size / sizeof(T));
  std::ifstream file(p, std::ios::binary);
  if (!file.read(reinterpret_cast<char *>(a.data()), size))
    throw std::runtime_error("Failed to read " + p.string());
  return a;
}

template <class T> void emit(std::ostream &out, const T &v) {
  out.write(reinterpret_cast<const char *>(&v), sizeof(T));
}

inline std::ofstream create(const fs::path &p) {
  std::ofstream file;
  file.exceptions(std::ios::badbit | std::ios::failbit);
  file.open(p, std::ios::binary);
  return file;
}

inline std::vector<Id> boundaries(const fs::path &source) {
  auto rows = load<Id>(source / "locations/train/rows");
  if (rows.size() < 2 || rows.front() ||
      !std::is_sorted(rows.begin(), rows.end()))
    throw std::runtime_error("Invalid training page boundaries");
  return rows;
}

// A pass over the training file in blocks, without mapping the whole corpus.
// Start is the position of the paragraph's first symbol in codes.
template <class F>
void scan(const fs::path &raw, const std::vector<Id> &rows, F visit) {
  std::ifstream codes(raw / "codes", std::ios::binary);
  std::vector<Id> buf(1 << 20);
  std::vector<Id> prefix;
  Id page = 0, row = 0, start = 0;
  while (codes) {
    codes.read(reinterpret_cast<char *>(buf.data()), buf.size() * sizeof(Id));
    if (codes.gcount() % sizeof(Id))
      throw std::runtime_error("Short symbol");
    auto end = buf.begin() + codes.gcount() / sizeof(Id);
    auto it = buf.begin();
    while (it != end) {
      auto stop = std::find(it, end, Id(0));
      if (stop == end) {
        prefix.insert(prefix.end(), it, stop);
        break;
      }
      while (page + 1 < rows.size() && row >= rows[page + 1])
        page++;
      if (page + 1 >= rows.size())
        throw std::runtime_error("Too many paragraphs");
      Line paragraph(it, stop);
      if (!prefix.empty()) {
        prefix.insert(prefix.end(), it, stop);
        paragraph = prefix;
      }
      visit(page, row, start, paragraph);
      start += paragraph.size() + 1;
      prefix.clear();
      row++;
      it = stop + 1;
    }
  }
  if (!codes.eof() || !prefix.empty() || row != rows.back())
    throw std::runtime_error("Incomplete training stream");
}

// A Collection has from one to three nonzero word IDs. Zero pads on the right.
using Form = std::array<Id, 3>;
inline Id width(Form x) { return 1 + (x[1] != 0) + (x[2] != 0); }
struct FormHash {
  size_t operator()(Form x) const {
    size_t t = x[0];
    for (Id i = 1; i < 3; i++)
      t = t * 1000003 + x[i];
    t ^= t >> 30;
    t *= 0xbf58476d1ce4e5b9ULL;
    t ^= t >> 27;
    return t;
  }
};

template <class F>
void capitals(Line a, const std::vector<uint8_t> &flags, F visit) {
  for (Id i = 0; i + 1 < a.size(); i++) {
    if (!(flags[a[i]] & 2) || !flags[a[i + 1]])
      continue;
    if (flags[a[i + 1]] & 2)
      visit(i, Form{a[i], a[i + 1], 0});
    if (i + 2 < a.size() && (flags[a[i + 2]] & 2))
      visit(i, Form{a[i], a[i + 1], a[i + 2]});
  }
}
