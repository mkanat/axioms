// Unlabelled paragraph positions. Word IDs are local to one experiment.
#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <span>
#include <stdexcept>
#include <string>
#include <string_view>
#include <tuple>
#include <unordered_map>
#include <vector>

namespace movement {
using Id = std::uint32_t;
using Path = std::filesystem::path;
using Words = std::vector<Id>;
using Text = std::span<const Id>;
constexpr Id limit = 6;
constexpr Id away = Id{1} << 31;
constexpr Id no_word = UINT32_MAX;
using Reply = std::array<Id, limit>;
static_assert(std::endian::native == std::endian::little);

inline void require(bool ok, std::string_view why) {
  if (!ok)
    throw std::runtime_error(std::string(why));
}
template <class T> std::vector<T> read(const Path &path) {
  auto bytes = std::filesystem::file_size(path);
  require(bytes % sizeof(T) == 0, "partial record");
  std::ifstream f(path, std::ios::binary);
  f.exceptions(std::ios::badbit | std::ios::failbit);
  std::vector<T> out(bytes / sizeof(T));
  if (bytes)
    f.read(reinterpret_cast<char *>(out.data()), bytes);
  return out;
}
struct Output {
  std::ofstream f;
  explicit Output(const Path &path) : f(path, std::ios::binary) {
    f.exceptions(std::ios::badbit | std::ios::failbit);
  }
  template <class T> void add(const T &v) {
    f.write(reinterpret_cast<const char *>(&v), sizeof(v));
  }
  void close() { f.close(); }
};

struct Rows {
  Words text, starts;
  explicit Rows(const Path &path) : text(read<Id>(path)) {
    require(!text.empty() && text.size() < away && text.front() == 0 &&
                text.back() == 0,
            "invalid rows");
    for (Id i = 0; i < text.size(); ++i)
      if (!text[i])
        starts.push_back(i + 1);
  }
  Id pages() const { return starts.size() - 1; }
  Id tokens() const { return text.size() - starts.size(); }
  Id page(Id p) const {
    require(p > 0 && p < text.size() && text[p], "non-word origin");
    return std::upper_bound(starts.begin(), starts.end(), p) - starts.begin() -
           1;
  }
  Text row(Id page) const {
    Id from = starts.at(page);
    return Text(text).subspan(from, starts.at(page + 1) - from - 1);
  }
  Reply after(Id at) const {
    Reply result{};
    if (!at) {
      result.fill(no_word);
      return result;
    }
    for (auto &w : result) {
      w = text.at(++at);
      if (!w)
        break;
    }
    return result;
  }
  // Training order resolves ties between identical reversed openings.
  bool earlier(Id i, Id j) const {
    while (text[i] && text[i] == text[j]) {
      --i;
      --j;
    }
    return text[i] == text[j] ? i < j : text[i] < text[j];
  }
};

struct Range {
  Id first = 0, last = 0, width = 0;
  Id size() const { return last - first; }
  bool operator==(const Range &) const = default;
};
inline std::uint64_t key(Range r) {
  return (std::uint64_t(r.first) << 32) | r.last;
}

struct Book : Rows {
  Words posts;
  Book(const Path &root, const std::string &side)
      : Rows(root / (side + ".text")),
        posts(read<Id>(root / (side + ".index"))) {
    require(posts.size() == tokens(), "incomplete index");
  }
  Text sites(Range r) const { return Text(posts).subspan(r.first, r.size()); }
  Range empty() const { return {0, Id(posts.size()), 0}; }
  // Widen an exact alignment to include one additional Mass on the left.
  // At the first mismatch leave the previous set of sites unchanged.
  bool extend(Range &r, Id w) const {
    if (!w)
      return false;
    auto at = [&](Id p) { return text[p - r.width]; };
    auto matches = std::ranges::equal_range(sites(r), w, {}, at);
    if (matches.empty())
      return false;
    auto begin = r.first + (matches.begin() - sites(r).begin());
    r = {Id(begin), Id(begin + matches.size()), r.width + 1};
    return true;
  }
  Range ending(Text prefix) const {
    Range r = empty();
    for (auto it = prefix.rbegin(); it != prefix.rend() && extend(r, *it);
         ++it) {
    }
    return r.width ? r : Range{};
  }
};

struct Sources {
  Book local, other;
  std::vector<uint8_t> letters;
  Sources(const Path &root, const std::string &side)
      : local(root, side), other(root, side == "en" ? "simple" : "en"),
        letters(read<uint8_t>(root / "letters")) {
    require(side == "en" || side == "simple", "unknown edition");
    require(local.pages() == other.pages(),
            "inconsistent training page counts");
  }
  const Book &get(Id site) const { return site & away ? other : local; }
  Id token(Id site, Id d = 0) const {
    return get(site).text[(site & ~away) + d];
  }
  Reply answer(Id site) const { return get(site).after(site & ~away); }
};

using Phrase = std::array<Id, 3>;
inline Phrase phrase(Text t) {
  require(!t.empty() && t.size() <= 3, "incorrect phrase width");
  Phrase p{};
  std::ranges::copy(t, p.begin());
  return p;
}
inline Text trim(const Phrase &p) {
  return Text(p).first(p[2] ? 3 : p[1] ? 2 : p[0] ? 1 : 0);
}
struct Link {
  Id table, level, count;
  Phrase x, y;
};
static_assert(sizeof(Link) == 9 * sizeof(Id));

// Keep each table's published order. The role swap is a separate trial.
struct Lexicon {
  std::vector<Link> links;
  std::map<Phrase, Words> by_y;
  std::vector<Words> excluded;
  Lexicon(const Path &dir, bool to_simple)
      : links(read<Link>(dir / "pairs")), excluded(links.size()) {
    for (Id i = 0; i < links.size(); ++i) {
      auto &e = links[i];
      if (!to_simple)
        std::swap(e.x, e.y);
      require(e.table <= 4 && e.level >= 1 && e.level <= 3 && e.x[0] && e.y[0],
              "invalid exchange");
      by_y[e.y].push_back(i);
    }
    for (auto [i, page] : read<std::array<Id, 2>>(dir / "excluded")) {
      require(links.at(i).table == 0, "invalid placement");
      excluded[i].push_back(page);
    }
    for (auto &v : excluded)
      std::ranges::sort(v);
  }
  bool witnessed(Id i, Id page) const {
    return std::ranges::binary_search(excluded[i], page);
  }
};
} // namespace movement
