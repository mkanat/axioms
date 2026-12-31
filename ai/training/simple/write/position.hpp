// Mass identities and exact signed positions. The writer receives one
// ordinary paragraph and a prefix of an account of the same subject.
#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <optional>
#include <span>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <unordered_map>
#include <vector>

namespace prose_pair {
using Id = uint32_t;
using Big = uint64_t;
using Path = std::filesystem::path;
using Words = std::vector<Id>;
using Row = std::span<const Id>;
constexpr Id end = 0, start = 1, pass = UINT32_MAX;
constexpr Id maximum = 64;
inline void check(bool ok, const std::string &message) {
  if (!ok)
    throw std::runtime_error(message);
}
inline Id at(Row row, Id i) { return i < row.size() ? row[i] : end; }
inline Id left(Row row, Id i, Id d) { return i >= d ? row[i - d] : start; }
inline std::pair<std::string, std::string> pair_text(const std::string &line) {
  auto i = line.find('\t');
  check(i != line.npos && line.find('\t', i + 1) == line.npos,
        "Expected two text fields");
  return {line.substr(0, i), line.substr(i + 1)};
}
inline Big key(Id x, Id y) { return (Big(x) << 32) | y; }
struct Alphabet {
  std::unordered_map<std::string, Id> ids;
  std::vector<std::string> mass{"", ""};
  Id id(const std::string &text) {
    auto [i, new_word] = ids.try_emplace(text, Id(mass.size()));
    if (new_word)
      mass.push_back(text);
    check(mass.size() < (1u << 30), "Exceeded vocabulary");
    return i->second;
  }
  Words read(const std::string &line) {
    std::istringstream input(line);
    Words row;
    for (std::string token; input >> token;)
      row.push_back(id(token));
    return row;
  }
  std::string show(Row w) const {
    std::string s;
    for (auto x : w) {
      if (x == end || x == pass)
        break;
      if (!s.empty())
        s.push_back(' ');
      s += mass.at(x);
    }
    return s;
  }
  void save(const Path &p) const {
    std::ofstream f(p);
    for (auto &w : mass)
      f << w << '\n';
    f.close();
    check(f.good(), "Cannot save spellings");
  }
};
struct Pair {
  Words source, target;
};
using Books = std::vector<Pair>;
inline Books train(const Path &path, Alphabet &abc) {
  std::ifstream in(path);
  check(in.good(), "Could not open paired rows");
  Books pairs;
  for (std::string line; std::getline(in, line);) {
    auto [s, t] = pair_text(line);
    pairs.push_back({abc.read(s), abc.read(t)});
  }
  check(in.eof() && !pairs.empty(), "Bad paired rows");
  return pairs;
}
inline Id distance(Id a, Id b) { return std::max(a, b) - std::min(a, b); }

// a and b are the numbers of Masses through the latest matched pair.
// The width of agreement is measured before consuming a new opening word.
struct Origin {
  Id a = 0, b = 0, width = 0;
  bool aligned(Row p) const { return b == p.size(); }
  bool exact(Row p) const { return a == p.size() && a == width && aligned(p); }
  Id state(Row p) const {
    if (p.empty())
      return 0;
    if (exact(p))
      return 1;
    return 2 + std::min<Id>(6, Id(p.size()) - b);
  }
  void extend(Row text, Row prefix) {
    check(!prefix.empty() && b < prefix.size(),
          "Expected a new visible position");
    Id n = prefix.size(), best = 0, length = 0;
    auto nearer = [&](Id j) {
      return std::tuple{distance(j, a + n - b), distance(j, n), j};
    };
    for (Id i = 1; i <= text.size(); ++i) {
      if (text[i - 1] != prefix.back())
        continue;
      Id w = 1;
      while (w < i && w < n && text[i - w - 1] == prefix[n - w - 1])
        ++w;
      if (w > length || (w == length && nearer(i) < nearer(best))) {
        length = w;
        best = i;
      }
    }
    if (length) {
      a = best;
      b = n;
      width = length;
    }
  }
  Id hold(Row text) const { return at(text, a); }
  Id advance(Row text, Row prefix) const {
    return at(text, a + prefix.size() - b);
  }
};
inline Origin align(Row text, Row prefix) {
  Origin at;
  for (Id i = 1; i <= prefix.size(); ++i)
    at.extend(text, prefix.first(i));
  return at;
}
struct Site {
  Id page, b;
  auto operator<=>(const Site &) const = default;
};
struct Count {
  Id value = pass, n = 0, total = 0;
  Site first{pass, pass};
  bool majority() const { return 2 * n > total; }
};
struct Votes {
  std::unordered_map<Id, Count> tab;
  Count winner;
  void add(Id v, Site at) {
    auto [it, fresh] = tab.try_emplace(v);
    auto &c = it->second;
    if (fresh || at < c.first)
      c.first = at;
    c.value = v;
    Id total = winner.total + 1;
    ++c.n;
    if (c.n > winner.n || (c.n == winner.n && c.first < winner.first))
      winner = c;
    winner.total = total;
  }
};
} // namespace prose_pair
