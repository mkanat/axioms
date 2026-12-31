#pragma once
#include "learn.hpp"
#include <sstream>

namespace elsewhere {
using namespace placement;
constexpr Id many = UINT32_MAX;
struct At {
  Id page;
  Id en = 0, simple = 0;
  static bool unique(Id i) { return i && i != many; }
  void note(bool second, Id i) {
    auto &at = second ? simple : en;
    at = at ? many : i;
  }
};
struct Term {
  Mass m;
  std::vector<At> pages;
  Id en = 0, simple = 0;
  explicit Term(Mass word) : m(word) {}
  void note(Id page, bool second, Id i) {
    if (pages.empty() || pages.back().page != page)
      pages.push_back({page});
    auto &at = pages.back();
    if (second && !at.simple)
      ++simple;
    if (!second && !at.en)
      ++en;
    at.note(second, i);
  }
};
struct Hash {
  size_t operator()(const Mass &m) const {
    return (size_t(m.tokens[0]) * 1000003 + m.tokens[1]) * 1000003 +
           m.tokens[2];
  }
};
struct Index {
  std::vector<Term> terms;
  std::unordered_map<Mass, Id, Hash> id;
  std::vector<std::pair<Id, Id>> questions;
  std::vector<bool> active;
  Index(const Corpus &data, Path path) : active(data.word.size()) {
    std::unordered_map<std::string, Id> names;
    for (Id i = 3; i < data.word.size(); ++i)
      names.emplace(data.word[i], i);
    auto take = [&](const std::string &raw) -> Id {
      std::istringstream stream(raw);
      Line words;
      for (std::string word; stream >> word;)
        words.push_back(names.at(word));
      require(!words.empty() && words.size() <= width, "Bad exchange");
      auto [it, fresh] = id.emplace(Mass(words), terms.size());
      if (fresh) {
        active[words.front()] = true;
        terms.emplace_back(it->first);
      }
      return it->second;
    };
    std::ifstream in(path);
    for (std::string row; std::getline(in, row);) {
      auto gap = row.find('\t');
      require(gap != std::string::npos, "Missing term");
      auto x = take(row.substr(0, gap));
      auto y = take(row.substr(gap + 1));
      questions.emplace_back(x, y);
    }
    require(in.eof() && !questions.empty(), "No questions");
    for (Id i = 0; i < data.rows.size(); ++i) {
      observe(data.rows[i].en, i, false);
      observe(data.rows[i].simple, i, true);
    }
  }
  void observe(Slice row, Id page, bool second) {
    for (Id j = 1; j + 1 < row.size(); ++j) {
      if (!active[row[j]])
        continue;
      Mass m;
      for (Id w = 0; w < width && j + w + 1 < row.size(); ++w) {
        m.tokens[w] = row[j + w];
        auto here = id.find(m);
        if (here != id.end())
          terms[here->second].note(page, second, j);
      }
    }
  }
};

} // namespace elsewhere
