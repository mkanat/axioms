// Each spelling has a 22 bit ID. Coordinates are unsigned within the row.
// The index sorts exact pairs of those IDs with an attached row number.
#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <span>
#include <stdexcept>
#include <vector>
namespace articles {
using Id = uint32_t;
using Wide = uint64_t;
using Path = std::filesystem::path;
constexpr Id word_bits = 22, row_bits = 20;
constexpr Id form = (1u << word_bits) - 1, address = (1u << row_bits) - 1;
constexpr Id lower = 1u << 22, numeric = 1u << 23, marked = 1u << 24;
constexpr Id width = 96, common_limit = 64, none = UINT32_MAX;
static_assert(2 * word_bits + row_bits == 64 &&
              std::endian::native == std::endian::little);
inline void require(bool test, const char *why) {
  if (!test)
    throw std::runtime_error(why);
}
struct At {
  Id value, at;
};
struct Row {
  std::vector<Id> text;
  std::vector<At> first;
  Id operator[](Id i) const { return text[i] & form; }
  Id size() const { return text.size(); }
};

struct Rows {
  std::vector<Row> data;
  Id vocabulary = 0, tokens = 0;
  Rows(const Path &p, bool hidden) {
    std::ifstream in(p, std::ios::binary);
    require(bool(in), "Cannot read visible paragraphs");
    Id size;
    std::vector<Id> seen(1u << word_bits, none);
    while (in.read(reinterpret_cast<char *>(&size), 4)) {
      require(size <= width, "Oversize paragraph");
      Row r;
      r.text.resize(size);
      if (size)
        require(
            bool(in.read(reinterpret_cast<char *>(r.text.data()), 4 * size)),
            "Truncated paragraph");
      Id row = data.size();
      for (Id i = 0; i < size; ++i) {
        auto &w = r.text[i];
        if (hidden && !(w & lower))
          w = 0;
        Id t = w & form;
        if (!t)
          continue;
        if (seen[t] != row) {
          seen[t] = row;
          r.first.push_back({w, i});
        }
        vocabulary = std::max(vocabulary, t);
        ++tokens;
      }
      data.push_back(std::move(r));
    }
    require(in.eof() && !in.gcount() && !data.empty(), "Bad end of file");
  }
  const Row &operator[](Id i) const { return data[i]; }
  Id size() const { return data.size(); }
};
struct Features {
  Id words = 0, adjacent = 0, word_rarity = 0, pair_rarity = 0;
  Id origins() const { return words + adjacent; }
  Id greatest() const { return std::max(word_rarity, pair_rarity); }
  void observe(Id strength, bool doublet) {
    if (doublet) {
      ++adjacent;
      pair_rarity = std::max(pair_rarity, strength);
    } else {
      ++words;
      word_rarity = std::max(word_rarity, strength);
    }
  }
};

struct Posting {
  Id begin;
  uint8_t count, strength;
  bool paired;
};
struct Origins {
  std::vector<Wide> events;
  std::vector<std::vector<Posting>> ready;
  Wide features = 0, comparisons = 0;
  void prepare(const Rows &r, Id first) {
    for (Id i = 0; i < r.size(); ++i) {
      Id left = 0;
      for (auto w : r[i].text) {
        Id right = w & form;
        if (right) {
          Wide site = (Wide(right) << row_bits) | (first + i);
          events.push_back(site);
          if (left)
            events.push_back((Wide(left) << (word_bits + row_bits)) | site);
        }
        left = right;
      }
    }
  }
  Origins(const Rows &en, const Rows &simple) : ready(simple.size()) {
    require(en.size() + simple.size() <= address, "Too many paragraphs");
    events.reserve(Wide(en.tokens + simple.tokens) * 2);
    prepare(en, 0);
    prepare(simple, en.size());
    require(events.size() < none, "Too many features");
    std::ranges::sort(events);
    events.erase(std::unique(events.begin(), events.end()), events.end());
    // Positions of the same Mass in one paragraph give one proposal.
    for (Id a = 0; a < events.size();) {
      auto key = events[a] >> row_bits;
      Id b = a + 1;
      while (b < events.size() && (events[b] >> row_bits) == key)
        ++b;
      if (b - a <= 2 * common_limit) {
        Id k = a;
        while (k < b && (events[k] & address) < en.size())
          ++k;
        if (a < k && k < b && k - a <= common_limit && b - k <= common_limit) {
          ++features;
          comparisons += Wide(k - a) * (b - k);
          Posting p{a, uint8_t(k - a), uint8_t(2 * common_limit + 1 - (b - a)),
                    key > form};
          for (Id j = k; j < b; ++j)
            ready[(events[j] & address) - en.size()].push_back(p);
        }
      }
      a = b;
    }
  }
  template <class F>
  void collect(Id i, std::vector<Features> &tally, F found) const {
    for (auto p : ready[i])
      for (Id a = p.begin; a < p.begin + p.count; ++a) {
        Id e = events[a] & address;
        auto &x = tally[e];
        if (!x.origins())
          found(e);
        x.observe(p.strength, p.paired);
      }
  }
};

enum Method {
  places,
  bag,
  start,
  numbers,
  uppercase,
  single,
  pair,
  seldom,
  anywhere,
  reflected,
  same_order,
  opposite,
  same_pair_count,
  singles_only,
  variants
};

inline Id score(Id a, Id b = 0, Id c = 0, Id d = 0) {
  return (a << 24) | (b << 16) | (c << 8) | d;
}
static_assert(width * 2 < 256 && common_limit * 2 < 256);

struct Vote {
  Id best = 0, row = none, ties = 0;
  void add(Id q, Id proposal) {
    if (!q || q < best)
      return;
    if (q > best) {
      best = q;
      row = proposal;
      ties = 1;
    } else {
      ++ties;
      row = std::min(proposal, row);
    }
  }
  bool unique_for(Id i) const { return ties == 1 && row == i; }
};
using Scores = std::array<Id, variants>;
struct Decisions {
  std::array<Vote, variants> vote{};
  Id candidates = 0;
  void add(const Scores &s, Id row) {
    ++candidates;
    for (Id k = 0; k < variants; ++k)
      vote[k].add(s[k], row);
  }
};
static_assert(sizeof(Decisions) == (3 * variants + 1) * 4);

struct Displacements {
  Id common = 0, leading = 0, digits = 0, caps = 0, forward = 0, backward = 0;
  Displacements(const Row &ordinary, const Row &simple,
                std::span<const Id> pos) {
    while (leading < ordinary.size() && leading < simple.size() &&
           ordinary[leading] && ordinary[leading] == simple[leading])
      ++leading;
    // Each first occurrence can be an origin. Count distinct first
    // occurrences that coincide under translation, or reflection.
    std::array<uint8_t, 2 * width> direct{}, reverse{};
    for (auto t : ordinary.first) {
      Id q = pos[t.value & form];
      if (q == none)
        continue;
      ++common;
      digits += bool(t.value & numeric);
      caps += bool(t.value & simple.text[q] & marked);
      forward = std::max<Id>(forward, ++direct[width + t.at - q]);
      backward = std::max<Id>(backward, ++reverse[t.at + q]);
    }
  }
  Scores rank(const Features &x) const {
    return {score(x.origins(), x.greatest(), forward, common),
            score(common),
            score(leading),
            score(digits),
            score(caps),
            x.words ? score(x.words, x.word_rarity, common) : 0,
            x.adjacent ? score(x.adjacent, x.pair_rarity, common) : 0,
            score(x.greatest(), x.origins(), common),
            score(x.origins(), x.greatest(), common),
            score(x.origins(), x.greatest(), backward, common),
            score(forward, common),
            score(backward, common),
            score(x.origins(), common),
            x.words ? score(x.words, x.word_rarity, forward, common) : 0};
  }
};

struct Result {
  std::vector<Decisions> en, simple;
  Wide candidates = 0;
  Result(const Rows &ordinary, const Rows &second)
      : en(ordinary.size()), simple(second.size()) {}
  void add(const Scores &scores, Id i, Id j) {
    en[i].add(scores, j);
    simple[j].add(scores, i);
    ++candidates;
  }
  void save(const Path &dir, const std::string &name) const {
    auto store = [&](const auto &table, const std::string &language) {
      std::ofstream out(dir / (name + "." + language), std::ios::binary);
      out.exceptions(std::ios::badbit | std::ios::failbit);
      out.write(reinterpret_cast<const char *>(table.data()),
                table.size() * sizeof(Decisions));
      out.close();
    };
    store(en, "en");
    store(simple, "simple");
  }
};
} // namespace articles
