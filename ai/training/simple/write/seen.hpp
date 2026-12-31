// Exact reuse checks on arbitrary spans of one to 36 real positions.
// The search never joins text across a row boundary.
#pragma once
#include "position.hpp"
#include <cstring>
namespace prose_pair {
inline bool contained(Row row, Row wanted) {
  return std::search(row.begin(), row.end(), wanted.begin(), wanted.end()) !=
         row.end();
}
class Search {
  static constexpr Id length = 36;
  Words text, positions;

public:
  explicit Search(const Books &books) {
    for (auto &source : books) {
      for (auto block : {Row(source.source), Row(source.target)}) {
        Id first = text.size();
        text.insert(text.end(), block.begin(), block.end());
        for (Id i = first; i < text.size(); ++i)
          positions.push_back(i);
        text.push_back(end);
      }
    }
    text.resize(text.size() + length, end);
    std::sort(positions.begin(), positions.end(), [&](Id a, Id b) {
      return std::memcmp(&text[a], &text[b], length * sizeof(Id)) < 0;
    });
  }
  bool includes(Row words) const {
    if (words.empty() || words.size() > length ||
        std::ranges::find(words, end) != words.end())
      throw std::runtime_error("Invalid exposure query");
    auto cmp = [&](Id pos) {
      return std::memcmp(&text[pos], words.data(), words.size_bytes());
    };
    auto it = std::lower_bound(positions.begin(), positions.end(), words,
                               [&](Id p, Row) { return cmp(p) < 0; });
    return it != positions.end() && cmp(*it) == 0;
  }
  bool long_match(Row words) const {
    Id width = std::min<Id>(words.size(), 16);
    if (!width)
      return false;
    for (Id i = 0; i + width <= words.size(); ++i)
      if (includes(words.subspan(i, width)))
        return true;
    return false;
  }
};
} // namespace prose_pair
