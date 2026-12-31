// Placement observations for a pair of English rows. The Python adapter
// supplies only the two tokenized texts and the alphabetic flag of each Mass.
#pragma once

#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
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
#include <utility>
#include <vector>

namespace placement {
using Id = uint32_t;
using Path = std::filesystem::path;
using Line = std::vector<Id>;
using Slice = std::span<const Id>;
constexpr Id start = 1, end = 2, width = 3;
constexpr Id folds = 3;
static_assert(std::endian::native == std::endian::little);

inline void require(bool condition, const std::string &description) {
  if (!condition)
    throw std::runtime_error(description);
}

struct Pair {
  Line en, simple;
};
using Dataset = std::vector<Pair>;

struct Corpus {
  std::vector<std::string> word{"", "", ""};
  std::vector<bool> alphabetic{false, false, false};
  Dataset rows;

  explicit Corpus(Path path) {
    std::ifstream names(path / "words");
    require(bool(names), "Missing vocabulary");
    std::string line;
    while (std::getline(names, line)) {
      require(line.size() >= 3 && (line[0] == '1' || line[0] == '0') &&
                  line[1] == '\t',
              "Bad vocabulary");
      alphabetic.push_back(line[0] == '1');
      word.push_back(line.substr(2));
    }
    require(names.eof(), "Vocabulary read error");
    std::ifstream inputs(path / "rows", std::ios::binary);
    require(bool(inputs), "Missing rows");
    Id t;
    bool target = false;
    Line data{start};
    while (inputs.read(reinterpret_cast<char *>(&t), sizeof t)) {
      if (t) {
        require(t > end && t < word.size(), "Invalid Mass");
        data.push_back(t);
      } else {
        data.push_back(end);
        if (target)
          rows.back().simple = std::move(data);
        else
          rows.push_back({std::move(data), {}});
        data = {start};
        target = !target;
      }
    }
    require(!inputs.gcount() && inputs.eof() && !target && data.size() == 1,
            "Truncated rows");
    require(!rows.empty(), "No paired observations");
  }

  bool letters(Slice phrase) const {
    return std::ranges::all_of(phrase, [&](Id w) { return alphabetic[w]; });
  }
};

struct Mass {
  std::array<Id, width> tokens{};
  Mass() = default;
  explicit Mass(Slice s) {
    assert(!s.empty() && s.size() <= width);
    std::ranges::copy(s, tokens.begin());
  }
  Slice span() const {
    auto n = width;
    while (n && !tokens[n - 1])
      --n;
    return Slice(tokens).first(n);
  }
  Id size() const { return span().size(); }
  auto operator<=>(const Mass &other) const = default;
};

inline std::string spelling(const Corpus &c, const Mass &m) {
  std::string result;
  for (Id t : m.span()) {
    if (!result.empty())
      result += ' ';
    result += c.word[t];
  }
  return result;
}

struct Link {
  Mass x, y;
  auto operator<=>(const Link &other) const = default;
};
inline bool intersect(Slice a, Slice b) {
  return std::ranges::any_of(
      a, [b](Id t) { return std::ranges::find(b, t) != b.end(); });
}
inline bool used(const Link &a, const Link &b) {
  return intersect(a.x.span(), b.x.span()) ||
         intersect(a.x.span(), b.y.span()) ||
         intersect(a.y.span(), b.x.span()) || intersect(a.y.span(), b.y.span());
}
inline bool fits(Slice data, Id i, Slice phrase) {
  if (i >= data.size() || data.size() - i < phrase.size())
    return false;
  return std::ranges::equal(data.subspan(i, phrase.size()), phrase);
}
inline bool present(Slice words, Slice phrase, Id skip = 0) {
  assert(!phrase.empty());
  for (Id i = 1; i + phrase.size() < words.size(); ++i) {
    if (i != skip && words[i] == phrase.front() && fits(words, i, phrase))
      return true;
  }
  return false;
}

struct Hit {
  Link candidate;
  Id page, i, j, round;
  // -1 denotes a learned origin immediately to the left. 1 denotes
  // the right. The two sizes also record skipped spans in the controls.
  int side;
  Id u, v;
  auto operator<=>(const Hit &other) const = default;

  Link seed(const Corpus &c) const {
    assert(side != 0);
    auto &pair = c.rows[page];
    Id a = side < 0 ? i - u : i + candidate.x.size();
    Id b = side < 0 ? j - v : j + candidate.y.size();
    return {Mass(Slice(pair.en).subspan(a, u)),
            Mass(Slice(pair.simple).subspan(b, v))};
  }
};
using Hits = std::vector<Hit>;

inline void unique(Hits &hits) {
  std::ranges::sort(hits);
  auto same = [](const Hit &a, const Hit &b) {
    // The phrases occur exactly once in each row, so the same row
    // implies the very same locations. Keep the first observation.
    if (a.candidate != b.candidate || a.page != b.page)
      return false;
    assert(a.i == b.i && a.j == b.j);
    return true;
  };
  hits.erase(std::unique(hits.begin(), hits.end(), same), hits.end());
}

using Neighbors = std::array<Id, 2>;
struct Variation {
  Id count = 0;
  Neighbors en{}, simple{};
  bool x = false, y = false;
  void add(const Corpus &c, const Hit &h) {
    auto &r = c.rows[h.page];
    Neighbors a{r.en[h.i - 1], r.en[h.i + h.candidate.x.size()]};
    Neighbors b{r.simple[h.j - 1], r.simple[h.j + h.candidate.y.size()]};
    if (!count) {
      en = a;
      simple = b;
    }
    x |= en != a;
    y |= simple != b;
    ++count;
  }
  bool allowed(Id threshold) const { return count >= threshold && x && y; }
};

using Table = std::map<Link, Variation>;
inline void append(Table &t, const Corpus &c, const Hits &hits) {
  for (auto &h : hits)
    t[h.candidate].add(c, h);
}

struct Anchors {
  std::map<Link, Id> support;
  std::unordered_map<Id, std::vector<Link>> lookup;
  explicit Anchors(const Table &counts, bool shuffle) {
    using Bin = std::tuple<Id, Id, Id>;
    std::map<Bin, std::vector<Link>> groups;
    for (auto &[k, e] : counts)
      if (e.allowed(2)) {
        if (shuffle)
          groups[{k.x.size(), k.y.size(), std::bit_width(e.count)}].push_back(
              k);
        else
          support[k] = e.count;
      }
    // A fixed half-turn within the ordered list. Retain accidental
    // coincidences and singleton bins. A complete spelling still has
    // to be found at the exact requested position.
    for (auto &[_, entries] : groups) {
      for (size_t j = 0; j < entries.size(); ++j) {
        auto &original = entries[j];
        auto &other = entries[(j + entries.size() / 2) % entries.size()];
        Link changed{original.x, other.y};
        support[changed] =
            std::max(support[changed], counts.at(original).count);
      }
    }
    for (auto &[k, count] : support)
      lookup[k.x.tokens[0]].push_back(k);
  }
};

// Try every interval immediately after an origin or before it. The
// other boundary must match as a literal Mass.
struct Finder {
  const Corpus &corpus;
  Id page;
  Slice a, b;

  Finder(const Corpus &c, Id r)
      : corpus(c), page(r), a(c.rows[r].en), b(c.rows[r].simple) {}

  void take(Hits &out, Id i, Id j, Id w, Id v, Id round, int side, Id u1, Id v1,
            const Link *anchor = nullptr) const {
    Slice x = a.subspan(i, w), y = b.subspan(j, v);
    if (!corpus.letters(x) || !corpus.letters(y) || intersect(x, y))
      return;
    Link key{Mass(x), Mass(y)};
    if (anchor && used(key, *anchor))
      return;
    if (present(a, x, i) || present(b, y, j) || present(a, y) || present(b, x))
      return;
    out.push_back({key, page, i, j, round, side, u1, v1});
  }

  void literal(Hits &out, Id skip = 0) const {
    if (a.size() < 3 || b.size() < 3)
      return;
    for (Id i = 1; i + 1 < a.size(); ++i) {
      if (!corpus.alphabetic[a[i]])
        continue;
      for (Id j = 1; j + 1 < b.size(); ++j) {
        if (!corpus.alphabetic[b[j]] || a[i] == b[j])
          continue;
        bool left = a[i - 1] == b[j - 1];
        if (!left && !skip)
          continue;
        for (Id x = 1; x <= width && i + x < a.size(); ++x) {
          if (!corpus.alphabetic[a[i + x - 1]])
            break;
          for (Id y = 1; y <= width && j + y < b.size(); ++y) {
            if (!corpus.alphabetic[b[j + y - 1]])
              break;
            bool right = a[i + x] == b[j + y];
            if (left && right) {
              take(out, i, j, x, y, 1, 0, 0, 0);
            } else if (skip && (left || right)) {
              // Control. One neighboring displacement can
              // range over 2 to skip+1 positions on each side.
              bool hit = false;
              for (Id u = 1; u <= skip && !hit; ++u) {
                for (Id v = 1; v <= skip; ++v) {
                  bool match =
                      left ? (i + x + u < a.size() && j + y + v < b.size() &&
                              a[i + x + u] == b[j + y + v])
                           : (u < i && v < j && a[i - u - 1] == b[j - v - 1]);
                  if (match) {
                    take(out, i, j, x, y, 2, left ? 1 : -1, u, v);
                    hit = true;
                    break;
                  }
                }
              }
            }
          }
        }
      }
    }
  }

  void adjacent(Hits &out, Id i, Id j, const Link &k, Id round) const {
    Id u = k.x.size(), v = k.y.size();
    // An interval with both exact edges is already a literal hit.
    if (a[i + u - 1] != b[j + v - 1]) {
      for (Id x = 1; x <= width && i + u + x < a.size(); ++x)
        for (Id y = 1; y <= width && j + v + y < b.size(); ++y)
          if (a[i + u + x] == b[j + v + y])
            take(out, i + u, j + v, x, y, round, -1, u, v, &k);
    }
    if (a[i] != b[j]) {
      for (Id x = 1; x <= width && x < i; ++x)
        for (Id y = 1; y <= width && y < j; ++y)
          if (a[i - x - 1] == b[j - y - 1])
            take(out, i - x, j - y, x, y, round, 1, u, v, &k);
    }
  }
  void via(Hits &out, const Anchors &seeds, Id round) const {
    for (Id i = 1; i + 1 < a.size(); ++i) {
      auto at = seeds.lookup.find(a[i]);
      if (at == seeds.lookup.end())
        continue;
      for (const auto &k : at->second) {
        if (!fits(a, i, k.x.span()))
          continue;
        for (Id j = 1; j + 1 < b.size(); ++j) {
          if (b[j] == k.y.tokens[0] && fits(b, j, k.y.span()))
            adjacent(out, i, j, k, round);
        }
      }
    }
  }
};

} // namespace placement
