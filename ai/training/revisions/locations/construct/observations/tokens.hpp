#pragma once
#include <cstdint>
#include <deque>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>

namespace observations {
using Id = std::uint32_t;
using Text = std::vector<Id>;
using View = std::string_view;
constexpr Id absent = 0, start = 1, end = 2, first = 3;

inline void require(bool ok, const char *why) {
  if (!ok)
    throw std::runtime_error(why);
}

inline View take(View &text, char separator) {
  auto stop = text.find(separator);
  auto value = text.substr(0, stop);
  text.remove_prefix(stop == View::npos ? value.size() : value.size() + 1);
  return value;
}

// Existing IDs name literal case-sensitive spellings. Never fold a spelling
// at lookup or admit a new one while answering a query.
class Vocabulary {
  std::deque<std::string> words;
  std::unordered_map<View, Id> ids;

public:
  Id lookup(View spelling) const {
    auto i = ids.find(spelling);
    return i == ids.end() ? absent : i->second;
  }

  Id add(View spelling) {
    require(!spelling.empty(), "No empty spelling");
    if (Id id = lookup(spelling))
      return id;
    Id n = first + words.size();
    words.emplace_back(spelling);
    ids.emplace(words.back(), n);
    return n;
  }

  Id size() const { return words.size(); }

  void save(const std::string &filename) const {
    std::ofstream file;
    file.exceptions(std::ios::failbit | std::ios::badbit);
    file.open(filename);
    for (auto &word : words)
      file << word << '\n';
    file.close();
  }

  void load(const std::string &filename) {
    std::ifstream file(filename);
    std::string word;
    Id n = first;
    while (std::getline(file, word)) {
      require(add(word) == n, "Repeated vocabulary item");
      ++n;
    }
    require(file.eof(), "Unreadable vocabulary");
  }
};

inline void encode(std::string &buf, Id n) {
  while (n > 127) {
    buf.push_back(static_cast<char>((n & 127) | 128));
    n >>= 7;
  }
  buf.push_back(static_cast<char>(n));
}

inline Id decode(std::istream &file) {
  Id n = 0;
  for (Id k = 0; k < 5; ++k) {
    int c = file.get();
    require(c >= 0 && (k < 4 || c < 16), "Incorrect compact integer");
    n |= Id(c & 127) << (7 * k);
    if (!(c & 128))
      return n;
  }
  throw std::runtime_error("Overlong integer");
}

inline void restore(std::istream &input, Id n, Id vocabulary, Text &row) {
  row.clear();
  row.push_back(start);
  for (Id j = 0; j < n; ++j) {
    Id word = decode(input);
    require(word >= first && word < first + vocabulary, "Unknown token");
    row.push_back(word);
  }
  row.push_back(end);
}
} // namespace observations
