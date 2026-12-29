// Sparse word comparisons. Only use with consistent records and legal Entity
// queries.
#include <algorithm>
#include <cstdint>
#include <numeric>
#include <unordered_map>
#include <vector>

using U = uint32_t;
using V = std::vector<U>;

struct Index {
  // Pair keys use two unsigned Entity IDs. Class zero means unseen.
  std::unordered_map<uint64_t, U> id;
  V offset, edges, limit, stack, seen;

  static uint64_t key(U a, U b) {
    return (uint64_t(std::min(a, b)) << 32) | std::max(a, b);
  }
  U lookup(U a, U b) const {
    auto it = id.find(key(a, b));
    return it == id.end() ? 0 : it->second;
  }

  bool build(const int32_t *facts, U count) {
    id.reserve(2 * count);
    V parent(2 * count + 1);
    std::iota(parent.begin(), parent.end(), 0);
    auto root = [&](U i) {
      while (i != parent[i])
        i = parent[i] = parent[parent[i]];
      return i;
    };
    V left(count), right(count);
    for (U i = 0; i < count; ++i) {
      const auto *f = facts + i * 4;
      left[i] = id.try_emplace(key(f[0], f[1]), id.size() + 1).first->second;
      right[i] = id.try_emplace(key(f[0], f[2]), id.size() + 1).first->second;
      if (f[3] == 0)
        parent[root(left[i])] = root(right[i]);
      if (f[3] > 0)
        std::swap(left[i], right[i]);
    }

    // Topologically number the contracted classes. Every edge goes forward.
    U n = id.size();
    V incoming(n + 1), order(1), number(n + 1);
    std::vector<V> succ(n + 1);
    for (U i = 0; i < count; ++i)
      if (facts[i * 4 + 3]) {
        U to = root(right[i]);
        succ[root(left[i])].push_back(to);
        ++incoming[to];
      }
    for (U i = 1; i <= n; ++i)
      if (parent[i] == i && !incoming[i])
        order.push_back(i);
    for (U i = 1; i < order.size(); ++i) {
      number[order[i]] = i;
      for (U j : succ[order[i]])
        if (!--incoming[j])
          order.push_back(j);
    }
    for (auto &[k, v] : id)
      if (!(v = number[root(v)]))
        return false;

    // An upper bound on any reachable class prunes fruitless searches.
    U size = order.size();
    limit.resize(size);
    for (U i = size - 1; i; --i) {
      limit[i] = i;
      for (U j : succ[order[i]])
        limit[i] = std::max(limit[i], limit[number[j]]);
    }
    edges.reserve(count);
    offset.resize(size + 1);
    for (U i = 1; i < size; ++i) {
      offset[i] = edges.size();
      for (U j : succ[order[i]])
        edges.push_back(number[j]);
      auto begin = edges.begin() + offset[i];
      std::sort(begin, edges.end());
      edges.erase(std::unique(begin, edges.end()), edges.end());
    }
    offset[size] = edges.size();
    stack.resize(size);
    seen.resize(size);
    return true;
  }

  U answer(U a, U b, U stamp, V &stack, V &seen) const {
    // Bits: first 1, tie 2, second 4.
    if (!a || !b)
      return 7;
    if (a == b)
      return 2;
    U source = std::min(a, b), goal = std::max(a, b);
    if (limit[source] < goal)
      return 7;
    stack[0] = source;
    U top = 1;
    while (top) {
      U v = stack[--top];
      for (U i = offset[v]; i < offset[v + 1]; ++i) {
        U u = edges[i];
        if (u == goal)
          return a < b ? 1 : 4;
        if (u > goal)
          break;
        if (limit[u] >= goal && seen[u] != stamp) {
          seen[u] = stamp;
          stack[top++] = u;
        }
      }
    }
    return 7;
  }
};

extern "C" {
Index *build(const int32_t *facts, U count) {
  auto *g = new Index;
  if (g->build(facts, count))
    return g;
  delete g;
  return nullptr;
}
void destroy(Index *g) { delete g; }
// Expose the same read-only compressed rows and reachability bounds to WGSL.
U view(Index *g, U k, U **data) {
  V &v = k == 0 ? g->offset : k == 1 ? g->edges : g->limit;
  *data = v.data();
  return v.size();
}
void encode(Index *g, U count, const U *queries, U *ids) {
  for (U i = 0; i < count; ++i) {
    U p = queries[i * 3];
    ids[i * 2] = g->lookup(p, queries[i * 3 + 1]);
    ids[i * 2 + 1] = g->lookup(p, queries[i * 3 + 2]);
  }
}
U search(Index *g, U count, const U *ids, U *masks, bool fallback) {
  U solved = 0;
  std::fill(g->seen.begin(), g->seen.end(), 0);
  for (U i = 0; i < count; ++i)
    if (!fallback || !masks[i]) {
      masks[i] =
          g->answer(ids[i * 2], ids[i * 2 + 1], i + 1, g->stack, g->seen);
      ++solved;
    }
  return solved;
}

#ifdef _OPENMP
void parallel_encode(const Index *g, U count, const U *queries, U *ids,
                     int threads) {
#pragma omp parallel for schedule(static) num_threads(threads)
  for (U i = 0; i < count; ++i) {
    U p = queries[i * 3];
    ids[i * 2] = g->lookup(p, queries[i * 3 + 1]);
    ids[i * 2 + 1] = g->lookup(p, queries[i * 3 + 2]);
  }
}

void parallel_search(const Index *g, U count, const U *ids, U *masks,
                     int threads) {
#pragma omp parallel num_threads(threads)
  {
    static thread_local V stack, seen;
    stack.resize(g->limit.size());
    seen.assign(g->limit.size(), 0);
#pragma omp for schedule(static)
    for (U i = 0; i < count; ++i)
      masks[i] = g->answer(ids[2 * i], ids[2 * i + 1], i + 1, stack, seen);
  }
}
#endif
}
