// Enumerate the same aligned observations for both experiments.
#pragma once
#include <algorithm>
#include <array>
#include <charconv>
#include <cstdint>
#include <fcntl.h>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>
#include <vector>

using Id = std::uint32_t;
using Pair = std::uint64_t;
constexpr Id depth = 4;
constexpr Id none = 0xffffffff;
using Wing = std::array<Id, depth>;

struct Table {
  size_t n;
  const Id *values;
  explicit Table(const std::string &name) {
    int fd = open(name.c_str(), O_RDONLY);
    struct stat s{};
    if (fd < 0 || fstat(fd, &s) || s.st_size <= 0 || (s.st_size % 4))
      throw std::runtime_error("Invalid table " + name);
    n = s.st_size / 4;
    auto p = mmap(nullptr, s.st_size, PROT_READ, MAP_PRIVATE, fd, 0);
    close(fd);
    if (p == MAP_FAILED)
      throw std::runtime_error("Mapping failed");
    values = static_cast<const Id *>(p);
  }
  Table(const Table &) = delete;
  ~Table() { munmap(const_cast<Id *>(values), n * 4); }
  Id operator[](size_t p) const { return values[p]; }
};

Pair pair_key(Id a, Id b) { return (Pair(a) << 32) | b; }

// A reference belongs to the 1%, 10% or full collection. Inclusion is nested.
// unsigned operations here are solely a deterministic sample of whole pages.
Id scale(Id page) {
  Id x = page + 17;
  x = (x ^ (x >> 16)) * 0x7feb352dU;
  x = (x ^ (x >> 15)) * 0x846ca68bU;
  Id slot = (x ^ (x >> 16)) % 100;
  return (slot == 0 ? 0 : (slot < 10 ? 1 : 2));
}

struct Training {
  Table starts, pages, text;
  Id levels;
  explicit Training(const std::string &path, Id l)
      : starts(path + "/links/index/starts"),
        pages(path + "/prose/train/pages"), text(path + "/links/index/text"),
        levels(l) {
    if (starts.n != pages.n + 1 || starts[pages.n] != text.n || text.n >= none)
      throw std::runtime_error("Bad dimensions");
  }
  void totals(auto &book) const {
    std::array<Pair, 3> docs{}, rows{}, tokens{};
    for (Id r = 0; r < pages.n; ++r) {
      Id s = scale(pages[r]);
      ++rows[s];
      docs[s] += (r == 0 || pages[r - 1] != pages[r]);
      tokens[s] += starts[r + 1] - starts[r] - 1;
    }
    for (Id s = 0; s < levels; ++s) {
      if (s) {
        docs[s] += docs[s - 1];
        rows[s] += rows[s - 1];
        tokens[s] += tokens[s - 1];
        book.placements[s] += book.placements[s - 1];
      }
      std::cerr << s << '\t' << docs[s] << '\t' << rows[s] << '\t' << tokens[s]
                << '\t' << book.placements[s] << '\n';
    }
  }
  void mass(auto &book, const std::string &path) const {
    std::ifstream words(path + "/links/index/words");
    std::vector<std::string> spellings;
    std::string line;
    while (std::getline(words, line)) {
      std::erase_if(line, [](char c) { return c < 'a' || c > 'z'; });
      spellings.push_back(line);
    }
    if (!words.eof() || spellings.empty() || !spellings[0].empty())
      throw std::runtime_error("Bad spellings");
    std::vector<Id> letters;
    std::vector<unsigned char> labels;
    for (Id r = 0; r < pages.n; ++r) {
      Id s = scale(pages[r]);
      if (s >= levels)
        continue;
      letters.clear();
      labels.clear();
      for (Id i = starts[r]; i + 1 < starts[r + 1]; ++i) {
        const std::string &w = spellings.at(text[i]);
        for (size_t p = 0; p < w.size(); ++p) {
          letters.push_back(w[p]);
          labels.push_back(1 + (p == 0));
        }
      }
      for (Id i = 0; i + 1 < letters.size(); ++i)
        book.note(pages[r], letters.data(), letters.size(), i, i + 1,
                  labels[i + 1], s);
    }
  }
  void mobility(auto &book) const {
    for (Id r = 0; r < pages.n; ++r) {
      Id s = scale(pages[r]);
      if (s >= levels)
        continue;
      const Id *x = text.values + starts[r];
      Id n = starts[r + 1] - starts[r] - 1;
      for (Id i = 0; i + 1 < n; ++i) {
        book.note(pages[r], x, n, i, i + 1, 1, s);
        if (i + 2 < n)
          book.note(pages[r], x, n, i, i + 2, 2, s);
      }
    }
  }
  void meaning(auto &book, const std::string &path) const {
    std::ifstream source(path + "/links/train.links.tsv");
    std::string line;
    while (std::getline(source, line)) {
      auto p = line.data();
      const auto end = p + line.size();
      std::array<Id, 4> fields;
      for (auto &y : fields) {
        auto result = std::from_chars(p, end, y);
        if (result.ec != std::errc() || result.ptr == end ||
            *result.ptr != '\t')
          throw std::runtime_error("Malformed link");
        p = line.data() + (result.ptr - line.data()) + 1;
      }
      const auto [r, i, j, y] = fields;
      if (r >= pages.n || j <= i || j > starts[r + 1] - starts[r] - 1)
        throw std::runtime_error("Link outside paragraph");
      if (j == i + 1 && scale(pages[r]) < levels)
        book.note(pages[r], text.values + starts[r],
                  starts[r + 1] - starts[r] - 1, i, i, y, scale(pages[r]));
    }
    if (!source.eof())
      throw std::runtime_error("Missing links");
  }
};
