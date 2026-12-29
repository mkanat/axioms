// Experimental index for distinct Entity triples on the word and dense samples.
// Reuse exactly the topological classes and graph from the GPU comparison.
#include "../gpu/search/index.cpp"
#include <array>
#include <bit>
#include <immintrin.h>
#include <memory>

using Id = uint16_t;
constexpr U width = 32;
struct alignas(64) Block {
  std::array<Id, width> id{};
  template <int mode> U match(Id value) const {
    if constexpr (mode == 2)
      return _mm512_cmpeq_epi16_mask(_mm512_load_si512(id.data()),
                                     _mm512_set1_epi16(value));
    else if constexpr (mode == 0) {
#pragma GCC novector
      for (U i = 0; i < width; ++i)
        if (id[i] == value)
          return U(1) << i;
      return 0;
    } else {
      for (U i = 0; i < width; ++i)
        if (id[i] == value)
          return U(1) << i;
      return 0;
    }
  }
};

struct Rows {
  // Class zero means absent. Word IDs are stored plus one for zero padding.
  V offset;
  std::vector<Block> keys, classes;
  std::vector<Block> short_rows;
  V long_row, bits;

  bool populate(const Index &g) {
    U n = g.limit.size();
    if (n > 65536)
      return false;
    U labels = 0;
    for (auto [pair, group] : g.id)
      labels = std::max(labels, U(pair));
    if (labels >= 65535)
      return false;
    offset.resize(labels + 2);
    for (auto [pair, group] : g.id) {
      ++offset[(pair >> 32) + 1];
      ++offset[U(pair) + 1];
    }
    for (U i = 1; i < offset.size(); ++i)
      offset[i] = offset[i - 1] + (offset[i] + width - 1) / width;
    keys.resize(offset.back());
    classes.resize(offset.back());
    V used(labels + 1);
    auto add = [&](U p, U x, U v) {
      U j = used[p]++, k = offset[p] + j / width;
      keys[k].id[j % width] = x + 1;
      classes[k].id[j % width] = v;
    };
    for (auto [pair, group] : g.id) {
      add(pair >> 32, U(pair), group);
      add(U(pair), pair >> 32, group);
    }
    // Compute strict closure by traversal. Deduplicate paths per row.
    short_rows.resize(n);
    long_row.resize(n);
    V seen(n), found;
    for (U i = n - 1; i; --i) {
      found.clear();
      auto visit = [&](U v) {
        for (U e = g.offset[v]; e < g.offset[v + 1]; ++e) {
          U u = g.edges[e];
          if (seen[u] != i) {
            seen[u] = i;
            found.push_back(u);
          }
        }
      };
      visit(i);
      for (U t = 0; t < found.size(); ++t)
        visit(found[t]);
      if (found.size() <= width)
        std::copy(found.begin(), found.end(), short_rows[i].id.begin());
      else {
        long_row[i] = bits.size() + 1;
        bits.resize(bits.size() + (n + 31) / 32);
        for (U v : found)
          bits[long_row[i] - 1 + v / 32] |= U(1) << (v % 32);
      }
    }
    return true;
  }

  template <int mode> U answer(U p, U x, U y) const {
    U a = 0, b = 0;
    if (p + uint64_t(1) >= offset.size() || x >= 65535 || y >= 65535)
      return 7;
    for (U k = offset[p]; k < offset[p + 1]; ++k) {
      U m = keys[k].match<mode>(x + 1), l = keys[k].match<mode>(y + 1);
      if (m)
        a = classes[k].id[std::countr_zero(m)];
      if (l)
        b = classes[k].id[std::countr_zero(l)];
      if (a && b)
        break;
    }
    if (!a || !b)
      return 7;
    if (a == b)
      return 2;
    U i = std::min(a, b), j = std::max(a, b);
    bool hit = long_row[i] ? (bits[long_row[i] - 1 + j / 32] >> (j % 32)) & 1
                           : short_rows[i].match<mode>(j);
    return hit ? (a < b ? 1 : 4) : 7;
  }
};

extern "C" Rows *prepare(const Index *g) {
  auto rows = std::make_unique<Rows>();
  return rows->populate(*g) ? rows.release() : nullptr;
}
extern "C" void release(Rows *r) { delete r; }
template <int mode>
void solve(const Rows *r, U count, const U *q, U *out, int threads) {
#pragma omp parallel for schedule(static) num_threads(threads)
  for (U i = 0; i < count; ++i)
    out[i] = r->answer<mode>(q[3 * i], q[3 * i + 1], q[3 * i + 2]);
}
extern "C" void scan(const Rows *r, U count, const U *q, U *out, int threads,
                     int mode) {
  if (mode == 2)
    solve<2>(r, count, q, out, threads);
  else if (mode == 1)
    solve<1>(r, count, q, out, threads);
  else
    solve<0>(r, count, q, out, threads);
}
