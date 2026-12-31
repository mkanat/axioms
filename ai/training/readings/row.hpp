#pragma once

#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Word = std::uint32_t;
using Byte = std::uint8_t;
constexpr int radius = 6, width = 2 * radius + 1, uses = 4;
constexpr Word first_on_page = 1u << 31;
struct Token {
  Word mass, frequency;
  bool letters;
};
using Line = std::array<Token, width>;
using Panel = std::array<Line, uses>;

// A small exact map for the Masses of one question in one shard.
struct Lookup {
  static constexpr int slots = 128;
  static_assert(width * uses < slots);
  std::array<Word, slots> words{}, bits{};
  int cell(Word id) const {
    int i = id % slots;
    while (words[i] && words[i] != id)
      i = (i + 1) % slots;
    return i;
  }
  bool add(Word id, Word value) {
    int i = cell(id);
    if (words[i])
      return false;
    words[i] = id;
    bits[i] = value;
    return true;
  }
  Word operator[](Word id) const { return bits[cell(id)]; }
};

// Zero means absent. Positive codes identify a Mass by its first place in the
// four supplied windows. A hidden word can never match a cue for a prediction.
struct Row {
  Word position, next;
  std::array<Byte, 2 * radius> code;
  bool first() const { return position & first_on_page; }
  Word offset() const { return position & ~first_on_page; }
  Byte at(int d) const { return code[d + radius - (d > 0)]; }
};

static_assert(sizeof(Row) == 20);

inline std::vector<Panel> load(const std::string &path) {
  std::ifstream input(path + ".views");
  Word count;
  if (!(input >> count))
    throw std::runtime_error("Missing queries");
  std::vector<Panel> result(count);
  for (auto &q : result)
    for (auto &line : q) {
      for (Token &t : line)
        if (!(input >> t.mass >> t.frequency >> t.letters))
          throw std::runtime_error("Incomplete window");
      if (line[radius].mass != q[0][radius].mass)
        throw std::runtime_error("Center spelling changed");
    }
  return result;
}

template <typename T> auto read_values(std::ifstream &f, Word n) {
  std::vector<T> items(n);
  if (n && !f.read(reinterpret_cast<char *>(items.data()), sizeof(T) * n))
    throw std::runtime_error("Incomplete input");
  return items;
}
inline std::vector<Word> read_words(std::string file) {
  std::ifstream f(file, std::ios::binary | std::ios::ate);
  auto length = f.tellg();
  if (length < 0 || length % sizeof(Word))
    throw std::runtime_error("Bad input " + file);
  f.seekg(0);
  return read_values<Word>(f, length / sizeof(Word));
}
