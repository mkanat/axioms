// Compare complete individual answers on synthetic symmetric rank tables.
// The proposed grouping and position of each Entity are provided to the
// encoder.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <sys/resource.h>
#include <vector>

using U = uint32_t;
using R = uint16_t;
using W = uint64_t;
using Levels = std::vector<R>;
using Clock = std::chrono::steady_clock;
constexpr U n = 4096, batch = 32768, trials = 24, header = 64;
U previous(U i) { return i * (i - 1) / 2; }
U slot(U a, U b) { return previous(std::max(a, b)) + std::min(a, b); }

struct Case {
  const char *name;
  U m, line_blocks_pct, internal_noise_pct, external_noise_pct;
};
struct Source {
  Levels ranks;
  std::vector<U> ids;
  U bits;
  Source(Case c, std::mt19937 &rng) : ranks(previous(n)), ids(n) {
    std::iota(ids.begin(), ids.end(), 0);
    std::shuffle(ids.begin(), ids.end(), rng);
    Levels external(previous(n / c.m));
    for (R &rank : external)
      rank = rng();
    auto noise = [&](U pct) {
      return std::uniform_int_distribution<U>(0, 99)(rng) < pct;
    };
    std::vector<bool> used(65536);
    for (U x = 0; x < n; ++x)
      for (U y = 0; y < x; ++y) {
        U a = x / c.m, b = y / c.m;
        R rank;
        if (a == b && a < n / c.m * c.line_blocks_pct / 100 &&
            !noise(c.internal_noise_pct))
          rank = (x - y) * (65536 / c.m);
        else if (a != b && !noise(c.external_noise_pct))
          rank = external[slot(a, b)];
        else
          rank = rng();
        ranks[slot(ids[x], ids[y])] = rank;
        used[rank] = true;
      }
    // Preserve the order of levels while removing unused values.
    Levels label(65536);
    U next = 0;
    for (U i = 0; i < 65536; i++)
      if (used[i])
        label[i] = next++;
    for (R &v : ranks)
      v = label[v];
    bits = std::bit_width(next - 1);
  }
  R get(U i, U j) const { return ranks[slot(i, j)]; }
};

// Encode one tile. Use one modal rank per gap on diagonal tiles,
// or one modal rank for the entire rectangle on other tiles.
struct Encoder {
  Levels buf, keys, base, patch;
  std::vector<U> counts = std::vector<U>(65536);
  U exact = 0;
  template <bool bitmap> void encode(Levels &out, bool diagonal, U m) {
    base.clear();
    U groups = diagonal ? m - 1 : 1;
    for (U k = 0; k < groups; ++k) {
      U best = 0;
      R rank = 0;
      auto visit = [&](U p) {
        U votes = ++counts[buf[p]];
        if (votes > best) {
          best = votes;
          rank = buf[p];
        }
      };
      if (diagonal) {
        for (U y = k + 1; y < m; ++y)
          visit(previous(y) + y - k - 1);
        for (U y = k + 1; y < m; ++y)
          counts[buf[previous(y) + y - k - 1]] = 0;
      } else {
        for (U j = 0; j < buf.size(); ++j)
          visit(j);
        for (R x : buf)
          counts[x] = 0;
      }
      base.push_back(rank);
    }
    patch.clear();
    for (U j = 0; j < buf.size(); ++j)
      if (buf[j] != base[keys[j]]) {
        patch.push_back(j);
        patch.push_back(buf[j]);
      }
    if (diagonal && patch.empty() &&
        std::adjacent_find(base.begin(), base.end(), std::greater_equal<R>()) ==
            base.end())
      ++exact;
    // Each set bit stores its replacement rank after a block of masks.
    // Five 16-bit entries per 64 positions: a prefix count and a bit mask.
    if constexpr (bitmap) {
      if (!patch.empty()) {
        U words = (buf.size() + 63) / 64;
        Levels bits(words * 5, 0);
        for (U j = 0; j < patch.size(); j += 2) {
          U position = patch[j];
          U prefix = 5 * (position / 64);
          bits[prefix + 1 + (position % 64) / 16] |= 1u << (position % 16);
          ++bits[prefix];
          bits.push_back(patch[j + 1]);
        }
        U seen = 0;
        for (U j = 0; j < words; ++j) {
          U count = bits[5 * j];
          bits[5 * j] = seen;
          seen += count;
        }
        patch.swap(bits);
      }
    }
    // Save only when strictly smaller than a raw tile.
    if (base.size() + patch.size() < buf.size()) {
      out.insert(out.end(), base.begin(), base.end());
      out.insert(out.end(), patch.begin(), patch.end());
    } else
      out.insert(out.end(), buf.begin(), buf.end());
  }
};

template <bool share, bool bitmap = false> struct Tiles {
  U m, shift, blocks, exact;
  Levels data;
  std::vector<W> directory;
  std::vector<U> location;
  Tiles(U m, const Source &s)
      : m(m), shift(std::countr_zero(m)), blocks(n / m), location(n) {
    for (U i = 0; i < n; ++i)
      location[s.ids[i]] = i;
    Encoder e;
    for (U a = 0; a < blocks; ++a)
      for (U b = 0; b < a; ++b) {
        if constexpr (share)
          directory.push_back(data.size());
        e.buf.clear();
        for (U x = 0; x < m; ++x)
          for (U y = 0; y < m; ++y)
            e.buf.push_back(s.get(s.ids[a * m + x], s.ids[b * m + y]));
        if constexpr (share) {
          e.keys.resize(m * m, 0);
          e.encode<bitmap>(data, false, m);
        } else
          data.insert(data.end(), e.buf.begin(), e.buf.end());
      }
    for (U a = 0; a < blocks; ++a) {
      directory.push_back(data.size());
      e.buf.clear();
      e.keys.clear();
      for (U x = 0; x < m; ++x)
        for (U y = 0; y < x; ++y) {
          e.buf.push_back(s.get(s.ids[a * m + x], s.ids[a * m + y]));
          e.keys.push_back(x - y - 1);
        }
      e.encode<bitmap>(data, true, m);
    }
    directory.push_back(data.size());
    exact = e.exact;
  }
  W bytes() const {
    return header + 2 * data.size() + 8 * directory.size() +
           4 * location.size();
  }
  R read(U tile, U index, U width, U head, U key) const {
    W start = directory[tile], end = directory[tile + 1];
    if (end - start == width)
      return data[start + index];
    W first = start + head;
    if (first == end)
      return data[start + key];
    if constexpr (bitmap) {
      static_assert(std::endian::native == std::endian::little);
      W off = first + 5 * (index / 64), mask;
      std::memcpy(&mask, &data[off + 1], 8);
      W bit = W(1) << (index % 64);
      if (!(mask & bit))
        return data[start + key];
      return data[first + 5 * ((width + 63) / 64) + data[off] +
                  std::popcount(mask & (bit - 1))];
    }
    U lo = 0, hi = (end - first) / 2;
    while (lo < hi) {
      U mid = (lo + hi) / 2;
      if (data[first + 2 * mid] < index)
        lo = mid + 1;
      else
        hi = mid;
    }
    W p = first + 2 * lo;
    return p < end && data[p] == index ? data[p + 1] : data[start + key];
  }
  R get(U i, U j) const {
    U a = location[i], b = location[j];
    if (a < b)
      std::swap(a, b);
    U u = a >> shift, v = b >> shift, x = a & (m - 1), y = b & (m - 1);
    if (u == v)
      return read((share ? previous(blocks) : 0) + u, previous(x) + y,
                  previous(m), m - 1, x - y - 1);
    U tile = previous(u) + v, l = x * m + y;
    if constexpr (share)
      return read(tile, l, m * m, 1, 0);
    else
      return data[tile * m * m + l];
  }
};

struct Query {
  U p, x, y;
};
using Answers = std::vector<uint8_t>;
template <class Index>
__attribute__((noinline)) void
answer(const Index &idx, const std::vector<Query> &qs, Answers &ans) {
  for (U i = 0; i < batch; ++i) {
    auto [p, x, y] = qs[i];
    R a = idx.get(p, x), b = idx.get(p, y);
    ans[i] = (a >= b) + (a > b);
  }
}
void test(Case c) {
  std::mt19937 gen(574738 + c.m);
  Source s(c, gen);
  Tiles<false> local(c.m, s);
  Tiles<true> shared(c.m, s);
  Tiles<true, true> bitmap(c.m, s);
  for (U x = 0; x < n; ++x)
    for (U y = 0; y < x; ++y)
      if (local.get(x, y) != s.get(x, y) || shared.get(x, y) != s.get(x, y) ||
          bitmap.get(x, y) != s.get(x, y))
        throw std::runtime_error("rank mismatch");
  std::vector<Query> qs(batch);
  std::array<Answers, 4> answers;
  for (auto &v : answers)
    v.resize(batch);
  for (U block = 0; block <= trials; ++block)
    for (U kind = 0; kind < 3; ++kind) {
      for (auto &[p, x, y] : qs) {
        U i = gen() % n, j, k;
        auto in = [&]() { return i / c.m * c.m + gen() % c.m; };
        do {
          j = kind ? in() : gen() % n;
        } while (j == i);
        do {
          k = kind == 1 ? in() : gen() % n;
        } while (k == i || k == j || (kind == 2 && k / c.m == i / c.m));
        p = s.ids[i];
        x = s.ids[j];
        y = s.ids[k];
      }
      std::array<U, 4> order{0, 1, 2, 3};
      std::shuffle(order.begin(), order.end(), gen);
      std::array<W, 4> times;
      for (U variant : order) {
        auto &ans = answers[variant];
        auto start = Clock::now();
        if (variant == 0)
          answer(s, qs, ans);
        else if (variant == 1)
          answer(local, qs, ans);
        else if (variant == 2)
          answer(shared, qs, ans);
        else
          answer(bitmap, qs, ans);
        times[variant] = std::chrono::duration_cast<std::chrono::nanoseconds>(
                             Clock::now() - start)
                             .count();
      }
      for (auto &ans : answers)
        if (ans != answers[0])
          throw std::runtime_error("answer mismatch");
      if (block)
        std::cout << c.name << ',' << c.m << ',' << local.exact << ','
                  << c.line_blocks_pct << ',' << c.internal_noise_pct << ','
                  << c.external_noise_pct << ',' << header + 2 * s.ranks.size()
                  << ',' << header + (s.ranks.size() * s.bits + 7) / 8 << ','
                  << local.bytes() << ',' << shared.bytes() << ','
                  << bitmap.bytes() << ',' << kind << ',' << block << ','
                  << times[0] << ',' << times[1] << ',' << times[2] << ','
                  << times[3] << '\n';
    }
}
int main() {
  std::cout << "case,m,exact,planted_pct,inside_noise,outside_noise,dense_"
               "bytes,packed_bytes,local_bytes,shared_bytes,bitmap_bytes,kind,"
               "block,dense_"
               "ns,local_ns,shared_ns,bitmap_ns\n";
  for (Case c : std::array<Case, 11>{{{"random", 64, 0, 100, 100},
                                      {"quartets", 4, 100, 0, 100},
                                      {"small", 16, 100, 0, 100},
                                      {"medium", 64, 100, 0, 100},
                                      {"large", 256, 100, 0, 100},
                                      {"partial", 64, 50, 0, 100},
                                      {"noisy", 64, 100, 5, 100},
                                      {"classes", 64, 100, 0, 0},
                                      {"few", 64, 100, 0, 1},
                                      {"some", 64, 100, 0, 10},
                                      {"many", 64, 100, 0, 50}}})
    test(c);
  rusage r{};
  getrusage(RUSAGE_SELF, &r);
  std::cerr << "peak KiB " << r.ru_maxrss << '\n';
}
