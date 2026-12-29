// Build the Boolean reachability matrix with one barrier per graph layer.
// Use this benchmark with 16-bit identifiers and distinct Entity triples only.
#include "rows.cpp"

struct Matrix {
  // Store a 32-column chunk of pair IDs only when the chunk has an entry.
  U chunks, stride;
  V base, group;
  std::unique_ptr<U[]> bits;

  void populate(const Index &g, int workers) {
    U count = g.limit.size();
    U labels = 0;
    for (auto [pair, v] : g.id)
      labels = std::max(labels, U(pair));
    chunks = (labels + 32) / 32;
    // Reserve one empty row for words absent from the record.
    base.resize((labels + 2) * chunks);
    group.resize(32);
    group.reserve(32 + 64 * g.id.size());
    auto add = [&](U p, U a, U v) {
      U &pos = base[p * chunks + a / 32];
      if (!pos) {
        pos = group.size();
        group.resize(pos + 32);
      }
      group[pos + a % 32] = v;
    };
    for (auto [pair, v] : g.id) {
      add(pair >> 32, U(pair), v);
      add(U(pair), pair >> 32, v);
    }
    stride = ((count + 511) / 512) * 16;
    bits.reset(new U[size_t(count) * stride]);
    V depth(count);
    std::vector<V> layers(1);
    for (U i = count; i-- > 0;) {
      for (U e = g.offset[i]; e < g.offset[i + 1]; ++e)
        depth[i] = std::max(depth[i], depth[g.edges[e]] + 1);
      if (depth[i] == layers.size())
        layers.emplace_back();
      layers[depth[i]].push_back(i);
    }
#pragma omp parallel num_threads(workers)
    {
      for (const V &layer : layers) {
#pragma omp for schedule(static)
        for (U k = 0; k < layer.size(); ++k) {
          U i = layer[k];
          U *row = bits.get() + i * stride;
          std::fill_n(row, stride, 0U);
          for (U e = g.offset[i]; e < g.offset[i + 1]; ++e) {
            U v = g.edges[e];
            row[v / 32] |= U(1) << (v % 32);
            const U *src = bits.get() + v * stride;
#pragma omp simd
            for (U w = v / 32; w < stride; ++w)
              row[w] |= src[w];
          }
        }
      }
    }
  }
};
extern "C" Matrix *assemble(const Index *g, int workers) {
  auto m = std::make_unique<Matrix>();
  m->populate(*g, g->limit.size() < 4096 ? 1 : workers);
  return m.release();
}
extern "C" void dispose(Matrix *m) { delete m; }

extern "C" void lookup(const Matrix *m, U count, const U *q, U *out,
                       int workers) {
  const U *base = m->base.data(), *group = m->group.data(),
          *bits = m->bits.get();
  U chunks = m->chunks, stride = m->stride, last = m->base.size() / chunks - 1;
#pragma omp parallel for simd schedule(static) num_threads(workers) simdlen(16)
  for (U k = 0; k < count; ++k) {
    U p = std::min(q[3 * k], last), x = q[3 * k + 1], y = q[3 * k + 2];
    U a = group[base[p * chunks + std::min(x / 32, chunks - 1)] + x % 32];
    U b = group[base[p * chunks + std::min(y / 32, chunks - 1)] + y % 32];
    U i = std::min(a, b), j = std::max(a, b);
    U found = (bits[i * stride + j / 32] >> (j % 32)) & 1;
    out[k] = (x >= last || y >= last || !i) ? 7
             : a == b                       ? 2
             : found                        ? (a < b ? 1 : 4)
                                            : 7;
  }
}
