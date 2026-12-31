#pragma once
#include "row.hpp"
#include <bit>

enum class View { both, left, hole };
constexpr std::array views = {View::both, View::left, View::hole};
inline bool visible(View view, int d) {
  return d && (view != View::left || d < 0) && (view != View::hole || d != 1);
}

enum Rule {
  exact,
  mirror,
  side,
  opposite,
  near,
  rare,
  alphabetic,
  shared,
  literal,
  same_offset,
  far_only,
  use_alone,
  two,
  first_page,
  fresh,
  rules
};
constexpr std::array<const char *, rules> names = {
    "exact", "mirror",     "side",   "opposite", "near",
    "rare",  "alphabetic", "shared", "literal",  "same_offset",
    "far",   "alone",      "two",    "first",    "fresh"};
using Mask = std::uint64_t;
// Store four answers to "does this use have an aligned cue?" per rule.
inline Word part(Mask bits, Rule r) { return (bits >> (uses * r)) & 15; }
inline Mask bit(int u, Rule r) { return Mask(1) << (u + uses * r); }
constexpr Word cap = 1000000;

inline bool qualifies(const Token &t) {
  return t.letters && t.frequency && t.frequency <= cap;
}

// The same central word in all four panels is given. A cue never counts if it
// occurs in any *other visible* window. The 'shared', 'literal', 'same_offset'
// and 'alone' controls deliberately retain such cues.
struct Columns {
  static constexpr int labels = width * uses + 1;
  Mask match[width][labels] = {};
  Word identical[width][labels] = {};
  bool common = false;
  Word supplied = 0;
  int half;
  Columns(const Panel &q, View v)
      : half(v == View::left ? radius / 2 : radius) {
    for (int code = 1; code < labels; ++code) {
      auto t = q[(code - 1) / width][(code - 1) % width];
      Word found = 0;
      for (int u = 0; u < uses; u++)
        for (int d = -radius; d <= radius; d++)
          if (visible(v, d) && q[u][radius + d].mass == t.mass)
            found |= 1u << u;
      if (!found)
        continue;
      bool sole = !(found & (found - 1));
      bool cue = qualifies(t) && t.mass != q[0][radius].mass;
      if (cue) {
        common |= !sole;
        if (sole)
          supplied |= found;
      }
      for (int u = 0; u < uses; u++) {
        if (!(found & (1u << u)))
          continue;
        for (int d = -radius; d <= radius; d++) {
          if (!visible(v, d) || q[u][radius + d].mass != t.mass)
            continue;
          identical[radius + d][code] |= 1u << u;
          match[radius + d][code] |= bit(u, same_offset);
          // Reflection compares the opposite training column to the same
          // supplied cue. It never changes the text used for writing.
          if (cue && sole)
            match[radius - d][code] |= bit(u, mirror);
          for (int j = -radius; j <= radius; j++) {
            if (!visible(v, j))
              continue;
            auto &m = match[radius + j][code];
            m |= bit(u, literal);
            if (t.letters && sole && t.mass != q[0][radius].mass)
              m |= bit(u, alphabetic);
            if (!cue)
              continue;
            m |= bit(u, shared);
            if (j * d > 0)
              m |= bit(u, use_alone);
            if (!sole)
              continue;
            m |= bit(u, near);
            if (t.frequency <= cap / 10)
              m |= bit(u, rare);
            if (j == d)
              m |= bit(u, exact);
            m |= bit(u, j * d > 0 ? side : opposite);
            if ((d <= -3 || d >= 3) && (j <= -3 || j >= 3))
              m |= bit(u, far_only);
          }
        }
      }
    }
  }

  Mask read(const Row &row) const {
    Mask used = 0, repeated = 0, unique = 0;
    for (int i = 0; i < 2 * radius; i++) {
      auto code = row.code[i];
      if (!code)
        continue;
      auto m = match[i + (i >= radius)][code];
      Mask one = Mask(1) << code;
      if (!(unique & one))
        repeated |= used & m;
      used |= m;
      if (part(m, near))
        unique |= one;
    }
    used |= Mask(part(repeated, near)) << (uses * two);
    if (row.first())
      used |= Mask(part(used, near)) << (uses * first_page);
    if (part(used, near) && !similar(row))
      used |= Mask(part(used, near)) << (uses * fresh);
    return used;
  }

  // Remove this training occurrence for all four uses if at least half
  // the visible Masses agree in position with *any* supplied context.
  bool similar(const Row &row) const {
    int counts[uses] = {};
    for (int i = 0; i < 2 * radius; ++i)
      for (Word m = identical[i + (i >= radius)][row.code[i]]; m; m &= m - 1)
        if (++counts[std::countr_zero(m)] >= half)
          return true;
    return false;
  }

  // Bit i says the center and all 2k positions around it were exactly
  // witnessed in a single row for use i. Query labels never enter this check.
  Word identical_at(const Row &r, int k) const {
    Word mask = 15;
    for (int d = 1; d <= k && mask; d++) {
      mask &= identical[radius - d][r.at(-d)] & identical[radius + d][r.at(d)];
    }
    return mask;
  }
};

struct Stream {
  std::vector<std::ifstream> files;
  explicit Stream(const std::string &prefix, int n = 4) {
    for (int i = 0; i < n; i++) {
      std::string name = prefix + ".0" + std::to_string(i) + ".rows";
      files.emplace_back(name, std::ios::binary);
      if (!files.back())
        throw std::runtime_error(name);
    }
  }
  template <class F> void each_panel(Word expected, F process) {
    Word consumed = 0;
    for (auto &f : files) {
      Word n;
      if (!f.read(reinterpret_cast<char *>(&n), sizeof(n)))
        throw std::runtime_error("Missing count");
      consumed += n;
      while (n) {
        Word chunk = std::min(n, 1u << 19);
        auto rows = read_values<Row>(f, chunk);
        for (const auto &r : rows)
          process(r);
        n -= chunk;
      }
    }
    if (consumed != expected)
      throw std::runtime_error("Incomplete position set");
  }
};
