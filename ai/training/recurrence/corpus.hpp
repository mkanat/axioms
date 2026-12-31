#pragma once
#include <array>
#include <cstdint>
#include <fstream>
#include <span>
#include <stdexcept>
#include <string>
#include <vector>

// Same positive spelling numbers as the shared casefolded position index.
// Zero stands for the respective boundary on each side of a row.
using Id = uint32_t;
using Count = uint64_t;
using Text = std::vector<Id>;
using Line = std::span<const Id>;

template <class T>
std::vector<T> read(const std::string &file, bool allow_empty = false) {
  std::ifstream f(file, std::ios::binary | std::ios::ate);
  std::streamoff bytes = f.tellg();
  if (bytes == 0 && allow_empty)
    return {};
  if (bytes < std::streamoff(sizeof(T)) || bytes % sizeof(T))
    throw std::runtime_error(file);
  std::vector<T> data(bytes / sizeof(T));
  f.seekg(0);
  if (!f.read(reinterpret_cast<char *>(data.data()), bytes))
    throw std::runtime_error(file);
  return data;
}

struct Corpus {
  Text text, starts, bounds;
  std::vector<uint8_t> characters;
  Corpus(const std::string &root, const std::string &out)
      : text(read<Id>(root + "/text")), starts(read<Id>(root + "/starts")),
        bounds(read<Id>(root + "/counts")),
        characters(read<uint8_t>(out + "/characters")) {
    if (starts.back() != text.size() || bounds.size() != characters.size() + 1)
      throw std::runtime_error("Inconsistent index");
  }
  Id count(Id w) const { return bounds[w + 1] - bounds[w]; }
  Line line(Id r) const {
    return Line(text.data() + starts[r], starts[r + 1] - starts[r] - 1);
  }
  Id rows() const { return starts.size() - 1; }
  bool letters(Id w) const { return characters[w]; }
};
