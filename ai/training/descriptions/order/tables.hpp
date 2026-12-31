// Sparse training tables for just the Masses occurring in a batch of requests.
// The inventory holds no target order, only unordered memberships, source
// positions, and counts of actual training observations.
#pragma once
#include <algorithm>
#include <array>
#include <charconv>
#include <cstdint>
#include <fstream>
#include <map>
#include <set>
#include <span>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>

namespace orders {
using Id = uint32_t;
using Key = uint64_t;
using View = std::string_view;
constexpr Id start = 1, end = 2, maximum = 7, extent = 1u << 21;
using Sequence = std::vector<Id>;
using SequenceView = std::span<const Id>;

inline void require(bool ok, View message) {
  if (!ok)
    throw std::runtime_error(std::string(message));
}
struct Edges {
  Id first = 0, last = 0;
  auto operator<=>(const Edges &) const = default;
};

enum Pattern { neither, just_a, just_b, ab, a_b, ba, b_a, mixed, patterns };
inline Pattern pattern(Edges a, Edges b) {
  if (!a.first)
    return b.first ? just_b : neither;
  if (!b.first)
    return just_a;
  if (a.last < b.first)
    return a.last + 1 == b.first ? ab : a_b;
  if (b.last < a.first)
    return b.last + 1 == a.first ? ba : b_a;
  return mixed;
}
inline int direction(Pattern p) {
  if (p == ab || p == a_b)
    return 1;
  if (p == ba || p == b_a)
    return -1;
  return 0;
}
inline Pattern reflected(Pattern p) {
  constexpr std::array opposite{neither, just_a, just_b, ba,
                                b_a,     ab,     a_b,    mixed};
  return opposite[p];
}
struct Row {
  Sequence tokens;
  std::vector<Edges> positions;
};
inline std::ifstream read(const std::string &path) {
  std::ifstream stream(path);
  require(stream.good(), "Cannot read input file");
  return stream;
}
template <class Action> void words(View text, Action visit) {
  while (!text.empty()) {
    auto stop = text.find(' ');
    require(stop != 0, "Empty word");
    visit(text.substr(0, stop));
    if (stop == View::npos)
      break;
    text.remove_prefix(stop + 1);
  }
}

struct Vocabulary {
  std::set<std::string> entries;
  std::unordered_map<View, Id> ids;

  explicit Vocabulary(const std::string &queries) {
    auto lines = read(queries);
    std::string line;
    while (std::getline(lines, line)) {
      auto split = line.find('\t');
      require(split != line.npos, "Incomplete request");
      words(View(line).substr(0, split),
            [&](View term) { entries.emplace(term); });
    }
    require(lines.eof() && entries.size() + 3 < extent,
            "Unreadable requests or excessive vocabulary");
    Id i = 3;
    for (auto &term : entries)
      ids.emplace(term, i++);
  }
  Id code(View text) const {
    auto i = ids.find(text);
    return i == ids.end() ? 0 : i->second;
  }
  void parse(Row &dest, View line) const {
    dest.tokens.clear();
    dest.positions.clear();
    auto split = line.find('\t');
    require(split && split != View::npos, "No positions");
    words(line.substr(0, split),
          [&](View s) { dest.tokens.push_back(code(s)); });
    line.remove_prefix(split + 1);
    auto next = [&]() {
      Id value = 0;
      auto result = std::from_chars(line.begin(), line.end(), value);
      require(result.ec == std::errc{}, "Invalid position");
      line.remove_prefix(result.ptr - line.begin());
      if (!line.empty()) {
        require(line.front() == ' ', "Expected separation");
        line.remove_prefix(1);
      }
      return value;
    };
    for (size_t i = 0; i < dest.tokens.size(); ++i) {
      Edges p{next(), next()};
      require(p.last >= p.first && (!p.first == !p.last), "Invalid interval");
      dest.positions.push_back(p);
    }
    require(line.empty(), "Excess positions");
  }
  std::vector<Row> requests(const std::string &path) const {
    std::vector<Row> result;
    auto lines = read(path);
    std::string line;
    while (std::getline(lines, line)) {
      auto &r = result.emplace_back();
      parse(r, line);
      const auto &t = r.tokens;
      require(t.size() >= 2 && t.size() <= maximum &&
                  std::ranges::is_sorted(t) && t.front() &&
                  t.front() != t.back(),
              "Expected a sorted, nontrivial input bag");
      for (size_t j = 1; j < t.size(); ++j)
        require(t[j] != t[j - 1] || r.positions[j] == r.positions[j - 1],
                "Inconsistent duplicate");
    }
    require(lines.eof(), "Incomplete requests");
    return result;
  }
};

inline Key key(Id a, Id b, Id c = 0) {
  return (Key(a) << 42) | (Key(b) << 21) | c;
}
using Order = std::array<Id, maximum>;
inline Order full(SequenceView words) {
  Order out{};
  std::copy(words.begin(), words.end(), out.begin());
  return out;
}
struct Votes {
  // A positive balance means that the alphabetically earlier Mass
  // ordinarily comes first. A strict majority supplies one preference.
  std::array<int, patterns> balance{};
  std::array<Id, patterns> total{};
  void add(Pattern shape, bool ahead) {
    balance[shape] += ahead ? 1 : -1;
    ++total[shape];
  }
};
using Counts = std::unordered_map<Key, Id>;
struct Tables {
  Counts local;
  std::unordered_map<Key, Votes> signs;
  std::set<Order> bags;
  std::map<Order, Id> whole;

  void request(const Sequence &tokens) {
    if (!bags.insert(full(tokens)).second)
      return;
    auto t = tokens;
    t.insert(t.begin(), start);
    t.push_back(end);
    for (Id i = 0; i + 1 < t.size(); ++i) {
      for (Id j = 1; j < t.size(); ++j) {
        if (i == j)
          continue;
        local.try_emplace(key(t[i], t[j]), 0);
        if (t[i] > end && t[j] > t[i])
          signs.try_emplace(key(t[i], t[j]));
        if (t[j] == end)
          continue;
        for (Id k = 1; k < t.size(); ++k)
          if (k != i && k != j)
            local.try_emplace(key(t[i], t[j], t[k]), 0);
      }
    }
  }
  Id count(Id a, Id b, Id c = 0) const {
    auto found = local.find(key(a, b, c));
    return found == local.end() ? 0 : found->second;
  }
  void observe(const Row &r) {
    Id n = r.tokens.size();
    Id prev2 = 0, prev = start;
    auto bump = [&](Key k) {
      auto found = local.find(k);
      if (found != local.end())
        ++found->second;
    };
    bool complete = true;
    for (Id i = 0; i <= n; ++i) {
      Id w = i < n ? r.tokens[i] : end;
      if (prev && w) {
        bump(key(prev, w));
        if (prev2)
          bump(key(prev2, prev, w));
      }
      complete &= bool(w);
      prev2 = prev;
      prev = w;
    }
    if (complete && n <= maximum) {
      auto target = full(r.tokens);
      auto bag = target;
      // The trailing zero positions are padding, not members.
      for (Id i = 1; i < n; ++i)
        for (Id j = i; j && bag[j] < bag[j - 1]; --j)
          std::swap(bag[j], bag[j - 1]);
      if (bags.contains(bag))
        ++whole[target];
    }

    // The first and last occurrence of each Mass suffice for a strict
    // order. A row contributes at most once to each unordered comparison.
    for (Id i = 0; i < n; ++i) {
      Id x = r.tokens[i];
      if (!x || std::find(r.tokens.begin(), r.tokens.begin() + i, x) !=
                    r.tokens.begin() + i)
        continue;
      for (Id j = i + 1; j < n; ++j) {
        Id y = r.tokens[j];
        if (!y || y == x)
          continue;
        if (std::find(r.tokens.begin(), r.tokens.begin() + j, y) !=
            r.tokens.begin() + j)
          continue;
        if (std::find(r.tokens.begin() + j, r.tokens.end(), x) !=
            r.tokens.end())
          continue;
        bool ahead = x < y;
        auto found = signs.find(key(std::min(x, y), std::max(x, y)));
        if (found != signs.end()) {
          Pattern shape = ahead ? pattern(r.positions[i], r.positions[j])
                                : pattern(r.positions[j], r.positions[i]);
          found->second.add(shape, ahead);
        }
      }
    }
  }
  size_t learn(const Vocabulary &v, const std::string &path) {
    auto input = read(path);
    std::string line;
    Row row;
    size_t seen = 0;
    while (std::getline(input, line)) {
      v.parse(row, line);
      observe(row);
      ++seen;
    }
    require(input.eof(), "Incomplete teaching rows");
    return seen;
  }
};
} // namespace orders
