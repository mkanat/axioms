// Count observations in the original ten disjoint groups, plus the visible
// article. Expand to each training draw before taking conjunctions.
#pragma once
#include "../../position.hpp"
#include <charconv>
#include <chrono>
#include <iostream>
#include <limits>
#include <unordered_map>
#include <vector>

namespace reach {
using namespace prose;
using Key = uint64_t;
using Mask = uint16_t;
using Draws = uint32_t;
using Clock = std::chrono::steady_clock;
constexpr Id origins = 5, extent = origins + horizon;
constexpr Id distances = extent - 1;
constexpr Mask local = 1 << 10;
constexpr Draws all = (1u << 27) - 1;

// 0..10 A0, B0, A1, B1, ... A4, B4, full. 11..14 early unions.
// 15 supplied article alone. 16..26 the first eleven with article added.
inline Draws projections(Mask m) {
  Draws out = 0;
  for (Id i = 0; i < 5; ++i) {
    Mask levels = (1u << (i + 1)) - 1;
    bool a = m & levels;
    bool b = m & (levels << 5);
    if (a)
      out |= 1u << (2 * i);
    if (b)
      out |= 1u << (2 * i + 1);
    if (a || b)
      out |= 1u << (i == 4 ? 10 : 11 + i);
  }
  Draws accompanied = (m & local) ? 2047u : (out & 2047u);
  return out | (accompanied << 16) | (m & local ? 1u << 15 : 0);
}
inline Draws expand(Mask m) {
  static const auto lookup = [] {
    std::array<Draws, 2 * local> r{};
    for (Id i = 0; i < r.size(); ++i)
      r[i] = projections(i);
    return r;
  }();
  return lookup[m];
}

struct Probe {
  Id number, row, cut;
  Reply target;
};
static_assert(sizeof(Probe) == 9 * sizeof(Id));

struct Question {
  std::array<Id, extent> w{};
  Id k, h;
  Question(Span prefix, const Probe &p) {
    k = std::min<size_t>(prefix.size(), origins);
    h = std::find(p.target.begin(), p.target.end(), missing) - p.target.begin();
    require(k && h, "Empty question");
    require(std::all_of(p.target.begin() + h, p.target.end(),
                        [](Id x) { return x == missing; }),
            "Unexpected padding");
    require(std::all_of(p.target.begin(), p.target.begin() + h - 1,
                        [](Id x) { return x > 0; }),
            "Words after End");
    std::copy_n(prefix.end() - k, k, w.begin());
    std::copy_n(p.target.begin(), h, w.begin() + k);
  }
  Span words() const { return {w.data(), k + h}; }
  template <class F> void pairs(F f) const {
    for (Id j = k; j < k + h; ++j)
      for (Id i = 0; i < j; ++i)
        f(i, j);
  }
  template <class F> void windows(F f) const {
    for (Id j = k; j < k + h; ++j)
      f(words().first(j + 1).last(std::min(3u, j + 1)));
  }
  template <class F> void segments(F f) const {
    f(words().first(k));
    f(words().last(h));
    f(words().last(h + 1));
    f(words());
    windows(f);
  }
};

struct Questions {
  Text held;
  File<Id> pages;
  File<Probe> probes;
  explicit Questions(const Path &folder, const Path &dir)
      : held(folder), pages(folder / "pages"), probes(dir / "probes") {
    require(held.rows() == pages.size() && probes.size() > 0, "Input mismatch");
  }
  template <class F> void each(F f) const {
    Id before = 0;
    for (const auto &p : probes.view()) {
      auto row = held.row(p.row);
      require(p.cut && p.cut <= row.size() &&
                  p.number == held.starts[p.row] + p.cut - p.row - 3,
              "Invalid opening");
      require(p.number >= before, "Reordered opening");
      before = p.number;
      f(p, Question(row.first(p.cut), p));
    }
  }
  // Preserve prior End markers, and no End after the supplied prefix.
  Span given(const Probe &p) const {
    Id first = p.row;
    while (first > 0 && pages[first - 1] == pages[p.row])
      --first;
    Id lo = held.starts[first], hi = held.starts[p.row] + p.cut;
    return held.words.view().subspan(lo, hi - lo);
  }
};

// Hashes select a bucket only. Each lookup compares both exact IDs.
inline Key mix(Key x) {
  x ^= x >> 29;
  x *= 0x9e3779b185ebca87ULL;
  return x ^ (x >> 32);
}
inline Key combine(Id a, Id b) { return (Key(a) << 32) | b; }

// Read text in chunks with enough lookahead for the longest positive
// displacement. Every nonempty paragraph contributes exactly one trailing zero.
template <class Index> void scan(const Path &base, Index &idx, size_t chunk) {
  auto file = base / "links" / "index" / "text";
  auto n = std::filesystem::file_size(file);
  require(n % 4 == 0 && n / 4 < missing && n >= 4 * 4 && chunk > 0,
          "Invalid input size");
  n /= sizeof(Id);
  File<Id> pages(base / "prose" / "train" / "pages");
  File<uint8_t> groups(base / "prose" / "scale" / "groups");
  std::ifstream stream(file, std::ios::binary);
  stream.exceptions(std::ios::badbit | std::ios::failbit);
  std::vector<Id> block(chunk + distances);
  stream.read(reinterpret_cast<char *>(block.data()), 2 * sizeof(Id));
  require(!block[0] && !block[1], "Missing leading zeroes");
  size_t row = 0;
  auto group = [&]() -> Mask {
    auto g = groups[pages[row]];
    require(g < 10, "Invalid group");
    return 1u << g;
  };
  auto start = Clock::now();
  Mask g = group();
  bool first = true;
  for (size_t lo = 2, report = 1; lo < n; lo += chunk) {
    const auto width = std::min<size_t>(chunk, n - lo);
    const auto count = std::min<size_t>(chunk + distances, n - lo);
    stream.seekg(lo * sizeof(Id));
    stream.read(reinterpret_cast<char *>(block.data()), count * sizeof(Id));
    std::fill(block.begin() + count, block.end(), 0);
    for (size_t i = 0; i < width; ++i) {
      auto p = block.data() + i;
      if (*p) {
        idx.put(p, g);
        first = false;
      } else {
        require(!first, "Empty row");
        first = true;
        idx.end(g);
        ++row;
        if (lo + i + 1 < n)
          g = group();
      }
    }
    if (lo + width >= report * 268435456ull || lo + width == n) {
      std::cerr << lo + width << " / " << n << " positions, "
                << std::chrono::duration<double>(Clock::now() - start).count()
                << " s\n";
      ++report;
    }
  }
  idx.finish();
  require(row == pages.size() && first, "Training page mismatch");
}

template <class Record>
void publish(const Path &path, const std::vector<Record> &v) {
  std::ofstream dest(path, std::ios::binary);
  dest.exceptions(std::ios::badbit | std::ios::failbit);
  dest.write(reinterpret_cast<const char *>(v.data()),
             v.size() * sizeof(Record));
  dest.close();
}
} // namespace reach
