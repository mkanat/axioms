// Build the pair lookup table and tie-contracted DAG for fixed integer inputs.
// All offsets, counts and identifiers in this bounded experiment fit in 32
// bits.
#include <algorithm>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <sys/resource.h>
#include <vector>

using Id = uint32_t;
using Key = uint64_t;
using Vec = std::vector<Id>;
using Clock = std::chrono::steady_clock;

struct Fact {
  Id subject, first, second;
  int32_t answer;
};
struct Input {
  Id entities;
  std::vector<Fact> rows;

  void words(Id copies) {
    entities = 6119 * copies;
    std::vector<Fact> base(34691);
    for (auto &r : base)
      if (!(std::cin >> r.subject >> r.first >> r.second >> r.answer))
        throw std::runtime_error("Missing words");
    rows.reserve(base.size() * copies);
    for (Id i = 0; i < entities; i += 6119)
      for (auto r : base)
        rows.push_back({r.subject + i, r.first + i, r.second + i, r.answer});
  }

  void hub() {
    entities = 1000001;
    rows.reserve(entities - 2);
    for (Id i = 1; i + 1 < entities; ++i)
      rows.push_back({0, i, i + 1, -1});
    std::mt19937 rng(7192);
    std::shuffle(rows.begin(), rows.end(), rng);
  }

  void connected() {
    entities = 1000001;
    Vec p(entities);
    std::iota(p.begin(), p.end(), 0);
    std::mt19937 rng(7192);
    std::shuffle(p.begin(), p.end(), rng);
    rows.reserve(2 * entities);
    for (Id i = 1; i + 1 < entities; ++i) {
      rows.push_back({p[i], p[i - 1], p[i + 1], i % 4 ? -1 : 0});
      if (i + 2 < entities)
        rows.push_back({p[i], p[i + 1], p[i + 2], -1});
    }
    std::shuffle(rows.begin(), rows.end(), rng);
  }

  template <typename F> void pairs(F visit) const {
    Id pos = 0;
    for (auto r : rows)
      for (auto alt : {r.first, r.second})
        visit(std::min(alt, r.subject), std::max(alt, r.subject), pos++);
  }
};

// Count into offsets[owner], then use the ends as backwards scatter cursors.
void prefix(Vec &offset) {
  std::partial_sum(offset.begin(), offset.end(), offset.begin());
}
struct Entry {
  Id a, b, id;
};
struct Item {
  Id b, id;
};
Key pack(Id a, Id b) { return (Key(a) << 32) | b; }

struct Lookup {
  Vec offsets;
  std::vector<Entry> flat;
  std::vector<Item> local;
  Id pairs = 0;
  Id mask = 0;

  void sort_all(const Input &in, Vec &ids) {
    flat.reserve(ids.size());
    in.pairs([&](Id a, Id b, Id pos) { flat.push_back({a, b, pos}); });
    std::sort(flat.begin(), flat.end(),
              [](auto x, auto y) { return pack(x.a, x.b) < pack(y.a, y.b); });
    Key last = 0;
    for (auto e : flat) {
      auto key = pack(e.a, e.b);
      if (key != last) {
        last = key;
        flat[pairs] = {e.a, e.b, pairs};
        ++pairs;
      }
      ids[e.id] = pairs - 1;
    }
    flat.resize(pairs);
  }

  void bucket(const Input &in, Vec &ids) {
    offsets.resize(in.entities + 1);
    in.pairs([&](Id a, Id, Id) { ++offsets[a]; });
    prefix(offsets);
    local.resize(ids.size());
    in.pairs([&](Id a, Id b, Id pos) { local[--offsets[a]] = {b, pos}; });
    for (Id a = 0; a < in.entities; ++a) {
      Id start = offsets[a], end = offsets[a + 1];
      offsets[a] = pairs;
#ifdef DIRECT_ROW
      // Replace a large sort with a presence table indexed by the larger ID.
      if (end - start >= in.entities) {
        Vec rank(in.entities, UINT32_MAX);
        for (Id j = start; j < end; ++j)
          rank[local[j].b] = 0;
        Id next = pairs;
        for (auto &i : rank)
          if (i == 0)
            i = next++;
        for (Id j = start; j < end; ++j)
          ids[local[j].id] = rank[local[j].b];
        for (Id b = 0; b < in.entities; ++b)
          if (rank[b] != UINT32_MAX) {
            local[pairs] = {b, pairs};
            ++pairs;
          }
        continue;
      }
#endif
      std::sort(local.begin() + start, local.begin() + end,
                [](auto x, auto y) { return x.b < y.b; });
      Id last = a;
      for (Id j = start; j < end; ++j) {
        auto e = local[j];
        if (e.b != last) {
          last = e.b;
          local[pairs] = {e.b, pairs};
          ++pairs;
        }
        ids[e.id] = pairs - 1;
      }
    }
    offsets.back() = pairs;
    local.resize(pairs);
  }

  // Linear probing. Valid canonical pairs always have b>0.
  Id slot(Id a, Id b) const {
    Key key = pack(a, b);
    key = (key ^ (key >> 30)) * 0xbf58476d1ce4e5b9ULL;
    key = (key ^ (key >> 27)) * 0x94d049bb133111ebULL;
    Id i = (key ^ (key >> 31)) & mask;
    while (flat[i].b && (flat[i].a != a || flat[i].b != b))
      i = (i + 1) & mask;
    return i;
  }

  void hash(const Input &in, Vec &ids) {
    Id capacity = 1;
    while (4 * capacity < 5 * ids.size())
      capacity *= 2;
    mask = capacity - 1;
    flat.resize(capacity);
    in.pairs([&](Id a, Id b, Id pos) {
      Entry &e = flat[slot(a, b)];
      if (!e.b)
        e = {a, b, pairs++};
      ids[pos] = e.id;
    });
  }

  Id check(Id a, Id b) const {
    if (mask) {
      auto e = flat[slot(a, b)];
      assert(e.b);
      return e.id;
    }
    if (!offsets.empty()) {
      auto end = local.begin() + offsets[a + 1];
      auto i = std::lower_bound(local.begin() + offsets[a], end, b,
                                [](auto x, Id y) { return x.b < y; });
      assert(i != end && i->b == b);
      return i->id;
    }
    auto i = std::lower_bound(flat.begin(), flat.end(), pack(a, b),
                              [](auto x, Key y) { return pack(x.a, x.b) < y; });
    assert(i != flat.end() && i->a == a && i->b == b);
    return i->id;
  }
};

struct Graph {
  Lookup table;
  Vec offsets, edges;
  Vec ids;
  void contract(const Input &in) {
    Vec parent(table.pairs);
    std::iota(parent.begin(), parent.end(), 0);
    auto root = [&](Id i) {
      while (parent[i] != i)
        i = parent[i] = parent[parent[i]];
      return i;
    };
    for (Id i = 0; i < in.rows.size(); ++i)
      if (in.rows[i].answer == 0)
        parent[root(ids[2 * i])] = root(ids[2 * i + 1]);

    // Assign groups in order of first occurrence, independently of the table.
    Vec group(table.pairs, UINT32_MAX);
    Id n = 0;
    for (auto &i : ids) {
      auto &g = group[root(i)];
      if (g == UINT32_MAX)
        g = n++;
      i = g;
    }
    Vec incoming(n), start(n + 1);
    auto arrows = [&](auto visit) {
      for (Id i = 0; i < in.rows.size(); ++i) {
        auto r = in.rows[i];
        if (r.answer) {
          auto u = ids[2 * i], v = ids[2 * i + 1];
          if (r.answer > 0)
            std::swap(u, v);
          visit(u, v);
        }
      }
    };
    arrows([&](Id u, Id v) {
      ++incoming[v];
      ++start[u];
    });
    prefix(start);
    Vec targets(start.back());
    arrows([&](Id u, Id v) { targets[--start[u]] = v; });

    Vec order, number(n);
    order.reserve(n);
    for (Id i = 0; i < n; ++i)
      if (!incoming[i])
        order.push_back(i);
    for (Id i = 0; i < order.size(); ++i) {
      auto u = order[i];
      number[u] = i;
      for (Id j = start[u]; j < start[u + 1]; ++j)
        if (!--incoming[targets[j]])
          order.push_back(targets[j]);
    }
    if (order.size() != n)
      throw std::runtime_error("Cycle");
    offsets.reserve(n + 1);
    edges.reserve(targets.size());
    for (auto u : order) {
      offsets.push_back(edges.size());
      for (Id j = start[u]; j < start[u + 1]; ++j)
        edges.push_back(number[targets[j]]);
      auto begin = edges.begin() + offsets.back();
      std::sort(begin, edges.end());
      edges.erase(std::unique(begin, edges.end()), edges.end());
    }
    offsets.push_back(edges.size());
    for (auto &item : table.flat)
      if (item.b)
        item.id = number[group[root(item.id)]];
    for (auto &item : table.local)
      item.id = number[group[root(item.id)]];
    for (auto &i : ids)
      i = number[i];
  }

  Key payload() const {
    return table.flat.size() * sizeof(Entry) +
           table.local.size() * sizeof(Item) +
           (table.offsets.size() + offsets.size() + edges.size()) * sizeof(Id);
  }

  Key verify(const Input &in) const {
    in.pairs(
        [&](Id a, Id b, Id pos) { assert(table.check(a, b) == ids[pos]); });
    for (Id i = 0; i < in.rows.size(); ++i) {
      Id a = ids[2 * i], b = ids[2 * i + 1];
      int sign = in.rows[i].answer;
      assert((a > b) - (a < b) == sign);
      if (sign) {
        if (a > b)
          std::swap(a, b);
        assert(std::binary_search(edges.begin() + offsets[a],
                                  edges.begin() + offsets[a + 1], b));
      }
    }
    Key fingerprint = 0;
    for (auto seq : {&ids, &offsets, &edges})
      for (auto i : *seq)
        fingerprint = fingerprint * 1000003 + i;
    return fingerprint;
  }
};

int main(int argc, char **argv) {
  if (argc != 3)
    return 1;
  Input in;
  std::string mode = argv[1], algorithm = argv[2];
  if (mode == "connected")
    in.connected();
  else if (mode == "hub")
    in.hub();
  else if (mode == "words" || mode == "copies")
    in.words(mode == "words" ? 1 : 164);
  else
    return 2;
  auto t = Clock::now();
  Graph g;
  g.ids.resize(2 * in.rows.size());
#ifdef DIRECT_ROW
  if (algorithm == "direct")
#else
  if (algorithm == "bucket")
#endif
    g.table.bucket(in, g.ids);
  else if (algorithm == "sort")
    g.table.sort_all(in, g.ids);
  else if (algorithm == "hash")
    g.table.hash(in, g.ids);
  else
    return 3;
  auto split = Clock::now();
  g.contract(in);
  auto end = Clock::now();
  rusage stats{};
  if (getrusage(RUSAGE_SELF, &stats))
    return 4;
  auto ns = [](auto dt) {
    return std::chrono::duration_cast<std::chrono::nanoseconds>(dt).count();
  };
  std::cout << mode << ',' << algorithm << ',' << in.entities << ','
            << in.rows.size() << ',' << g.table.pairs << ','
            << g.offsets.size() - 1 << ',' << g.edges.size() << ','
            << g.payload() << ',' << ns(split - t) << ',' << ns(end - t) << ','
            << stats.ru_maxrss << ',' << g.verify(in) << '\n';
}
