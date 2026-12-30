// Compiler experiment for one-line UTF-8 word CSVs. See FORMAT.md.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <string_view>
#include <sys/resource.h>
#include <unordered_map>
#include <vector>

using namespace std;
using U = uint32_t;
using V = vector<U>;
using Clock = chrono::steady_clock;
static_assert(endian::native == endian::little);

U narrow(size_t x) {
  if (x >= UINT32_MAX)
    throw length_error("32-bit section overflow");
  return x;
}

struct Sets {
  V parent, size;
  explicit Sets(U n) : parent(n), size(n, 1) {
    iota(parent.begin(), parent.end(), 0);
  }
  U root(U x) {
    while (parent[x] != x) {
      parent[x] = parent[parent[x]];
      x = parent[x];
    }
    return x;
  }
  void join(U x, U y) {
    x = root(x);
    y = root(y);
    if (x == y)
      return;
    if (size[x] < size[y])
      swap(x, y);
    parent[y] = x;
    size[x] += size[y];
  }
  U compact() {
    fill(size.begin(), size.end(), UINT32_MAX);
    U n = 0;
    for (U i = 0; i < parent.size(); ++i) {
      auto r = root(i);
      if (size[r] == UINT32_MAX)
        size[r] = n++;
    }
    for (U &p : parent)
      p = root(p);
    for (U &p : parent)
      p = size[p];
    return n;
  }
};

struct Snapshot {
  array<V, 15> s;
  string bytes;
  U entities() const { return narrow(s[0].size() - 1); }
  U count() const { return narrow(s[3].size() / 4); }
  void parse(const string &path) {
    ifstream f(path);
    string line;
    if (!getline(f, line) ||
        !line.starts_with("subject,first,second,similarity"))
      throw runtime_error("expected word CSV");
    unordered_map<string, U> ids;
    s[0].push_back(0);
    while (getline(f, line)) {
      if (line.ends_with('\r'))
        line.pop_back();
      size_t p = 0;
      U base = narrow(s[3].size());
      for (int j = 0; j < 3; ++j) {
        string name;
        if (line.at(p) == '"') {
          ++p;
          while (true) {
            char c = line.at(p++);
            if (c == '"') {
              if (line.at(p) != '"')
                break;
              ++p;
            }
            name += c;
          }
        } else {
          auto start = p;
          while (line.at(p) != ',')
            ++p;
          name = line.substr(start, p - start);
        }
        if (line.at(p++) != ',')
          throw runtime_error("bad CSV");
        if (name.ends_with("[1]"))
          name.resize(name.size() - 3);
        if (name.empty())
          throw runtime_error("empty sense");
        auto [it, added] = ids.try_emplace(name, narrow(ids.size()));
        if (added) {
          bytes += name;
          s[0].push_back(narrow(bytes.size()));
        }
        for (size_t k = base; k < s[3].size(); ++k)
          if (s[3][k] == it->second)
            throw runtime_error("repeated Entity");
        s[3].push_back(it->second);
      }
      auto choice = string_view(line).substr(p);
      U mask = choice == "FIRST"    ? 1
               : choice == "EQUAL"  ? 2
               : choice == "SECOND" ? 4
                                    : 0;
      if (!mask)
        throw runtime_error("bad answer");
      s[3].push_back(mask);
      narrow(s[3].size());
    }
    if (f.bad() || !count())
      throw runtime_error("read failed or empty");
    auto &slots = s[2];
    slots.resize(narrow(ids.size() * 3 / 2 + 1));
    for (U i = 0; i < entities(); i++) {
      U h = 2166136261u;
      for (U j = s[0][i]; j < s[0][i + 1]; ++j)
        h = (h ^ uint8_t(bytes[j])) * 16777619u;
      size_t k = h % slots.size();
      while (slots[k])
        k = (k + 1) % slots.size();
      slots[k] = i + 1;
    }
    while (bytes.size() % 4)
      bytes.push_back(0);
  }
  void components() {
    Sets comp(entities());
    auto &facts = s[3];
    for (U i = 0; i < facts.size(); i += 4) {
      comp.join(facts[i], facts[i + 1]);
      comp.join(facts[i], facts[i + 2]);
    }
    U n = comp.compact();
    s[4].swap(comp.parent);
    s[5].resize(n + 1);
    s[6].resize(count());
    for (U i = 0; i < count(); ++i)
      ++s[5][s[4][facts[i * 4]] + 1];
    partial_sum(s[5].begin(), s[5].end(), s[5].begin());
    auto pos = s[5];
    for (U i = 0; i < count(); ++i)
      s[6][pos[s[4][facts[i * 4]]]++] = i;
  }

  // Sort both pair occurrences per decision. Rewrite the occurrence IDs
  // after merging equality groups. No table over unobserved pairs.
  void graph(bool dfs) {
    V group(2 * count());
    auto &facts = s[3];
    s[7].resize(entities() + 1);
    {
      V pos(entities() + 1);
      for (U i = 0; i < group.size(); ++i) {
        U a = facts[4 * (i / 2)], b = facts[4 * (i / 2) + 1 + i % 2];
        ++pos[min(a, b) + 1];
      }
      partial_sum(pos.begin(), pos.end(), pos.begin());
      vector<pair<U, U>> keys(group.size());
      for (U i = 0; i < group.size(); ++i) {
        U a = facts[4 * (i / 2)], b = facts[4 * (i / 2) + 1 + i % 2];
        keys[pos[min(a, b)]++] = {max(a, b), i};
      }
      U start = 0;
      for (U a = 0; a < entities(); ++a) {
        sort(keys.begin() + start, keys.begin() + pos[a]);
        U last = UINT32_MAX;
        for (; start < pos[a]; ++start) {
          auto [b, i] = keys[start];
          if (b != last) {
            s[8].push_back(b);
            last = b;
          }
          group[i] = narrow(s[8].size() - 1);
        }
        s[7][a + 1] = narrow(s[8].size());
      }
    }
    U n;
    {
      Sets ties(narrow(s[8].size()));
      for (U i = 0; i < count(); i++)
        if (facts[4 * i + 3] == 2)
          ties.join(group[i * 2], group[i * 2 + 1]);
      n = ties.compact();
      s[9].swap(ties.parent);
    }
    V start(n + 1), incoming(n), order, rank(n);
    auto edge = [&](U i) {
      U a = s[9][group[i * 2]], b = s[9][group[i * 2 + 1]];
      if (facts[i * 4 + 3] == 4)
        swap(a, b);
      return pair{a, b};
    };
    for (U i = 0; i < count(); i++)
      if (facts[i * 4 + 3] != 2)
        ++start[edge(i).first + 1];
    partial_sum(start.begin(), start.end(), start.begin());
    V arrows(start[n]);
    {
      V pos = start;
      for (U i = 0; i < count(); i++) {
        if (facts[i * 4 + 3] == 2)
          continue;
        auto [a, b] = edge(i);
        arrows[pos[a]++] = b;
        ++incoming[b];
      }
    }
    V().swap(group);
    for (U u = 0; u < n; ++u)
      sort(arrows.begin() + start[u], arrows.begin() + start[u + 1]);
    for (U i = 0; i < n; ++i)
      if (!incoming[i])
        order.push_back(i);
    for (U i = 0; i < order.size(); ++i) {
      U u = order[i];
      rank[u] = i;
      for (U j = start[u]; j < start[u + 1]; ++j)
        if (!--incoming[arrows[j]])
          order.push_back(arrows[j]);
    }
    if (order.size() != n)
      throw runtime_error("strict cycle");
    if (dfs) {
      // Reverse DFS finishing order is also topological. The indices
      // occupied by every vertex and its tree descendants are consecutive.
      V stack;
      V next = start;
      V entered(n, UINT32_MAX);
      s[13].resize(n);
      U left = n;
      for (auto root : order) {
        if (entered[root] != UINT32_MAX)
          continue;
        stack.push_back(root);
        entered[root] = left;
        while (!stack.empty()) {
          U u = stack.back();
          if (next[u] < start[u + 1]) {
            U v = arrows[next[u]++];
            if (entered[v] == UINT32_MAX) {
              stack.push_back(v);
              entered[v] = left;
            }
          } else {
            stack.pop_back();
            rank[u] = --left;
            s[13][left] = entered[u] - 1;
          }
        }
      }
      for (U u = 0; u < n; ++u)
        order[rank[u]] = u;
    }
    for (auto &id : s[9])
      id = rank[id];
    s[11].reserve(arrows.size());
    for (auto u : order) {
      s[10].push_back(narrow(s[11].size()));
      for (U j = start[u]; j < start[u + 1]; ++j)
        s[11].push_back(rank[arrows[j]]);
      auto first = s[11].begin() + s[10].back();
      sort(first, s[11].end());
      s[11].erase(unique(first, s[11].end()), s[11].end());
    }
    s[10].push_back(narrow(s[11].size()));
    s[12].resize(n);
    for (U u = n; u-- > 0;) {
      U hi = u;
      for (U j = s[10][u]; j < s[10][u + 1]; ++j)
        hi = max(hi, s[12][s[11][j]]);
      s[12][u] = hi;
    }
  }

  // A missing child row also makes the parent incomplete. Spend at most
  // a fixed number of insertions per edge and cap total list storage.
  void lists(U cap) {
    if (!cap)
      return;
    U n = narrow(s[12].size());
    const U budget = narrow(min<size_t>(64000000, 8ULL * n));
    if (n > budget)
      throw length_error("insufficient list budget");
    V &offset = s[13], &dest = s[14];
    offset.resize(n + 1);
    dest.reserve(budget);
    V seen(n, UINT32_MAX), row;
    for (U u = n; u-- > 0;) {
      row.clear();
      auto add = [&](U x) {
        if (seen[x] != u) {
          seen[x] = u;
          row.push_back(x);
        }
        return row.size() <= cap;
      };
      bool ok = true;
      for (U j = s[10][u]; ok && j < s[10][u + 1]; ++j) {
        U v = s[11][j];
        ok = add(v);
        for (U k = offset[v + 1]; ok && k < offset[v]; ++k)
          ok = dest[k] != 0 && add(dest[k]);
      }
      if (!ok || dest.size() + row.size() + u > budget)
        dest.push_back(0);
      else {
        sort(row.rbegin(), row.rend());
        dest.insert(dest.end(), row.begin(), row.end());
      }
      offset[u] = narrow(dest.size());
    }
    reverse(dest.begin(), dest.end());
    for (U &x : offset)
      x = narrow(dest.size() - x);
  }
  uint64_t save(const string &path) const {
    ofstream f;
    f.exceptions(ios::failbit | ios::badbit);
    f.open(path, ios::binary);
    array<uint64_t, 16> offset{136};
    for (int i = 0; i < 15; i++) {
      narrow(s[i].size());
      offset[i + 1] = offset[i] + (i == 1 ? bytes.size() : 4 * s[i].size());
    }
    f.write(s[13].size() == s[12].size() ? "SPACE002" : "SPACE001", 8);
    f.write(reinterpret_cast<const char *>(offset.data()), 128);
    for (int i = 0; i < 15; i++) {
      if (i == 1)
        f.write(bytes.data(), bytes.size());
      else if (!s[i].empty())
        f.write(reinterpret_cast<const char *>(s[i].data()), s[i].size() * 4);
    }
    f.close();
    return offset.back();
  }
};
int main(int argc, char **argv) try {
  if (argc != 4)
    throw runtime_error("write CSV FILE MAX_ROW_OR_ZERO_OR_dfs");
  Snapshot snap;
  auto start = Clock::now();
  snap.parse(argv[1]);
  auto labels = Clock::now();
  snap.components();
  auto comps = Clock::now();
  bool dfs = string_view(argv[3]) == "dfs";
  snap.graph(dfs);
  auto graph = Clock::now();
  if (!dfs)
    snap.lists(narrow(stoull(argv[3])));
  auto built = Clock::now();
  auto bytes = snap.save(argv[2]);
  auto end = Clock::now();
  rusage stats{};
  getrusage(RUSAGE_SELF, &stats);
  auto ns = [](auto dt) {
    return chrono::duration_cast<chrono::nanoseconds>(dt).count();
  };
  cout << snap.entities() << ',' << snap.count() << ',' << snap.s[8].size()
       << ',' << snap.s[12].size() << ',' << snap.s[11].size() << ','
       << count(snap.s[14].begin(), snap.s[14].end(), 0U) << ',' << bytes << ','
       << stats.ru_maxrss << ',' << ns(labels - start) << ','
       << ns(comps - labels) << ',' << ns(graph - comps) << ','
       << ns(built - graph) << ',' << ns(end - built) << '\n';
  return 0;
} catch (const exception &err) {
  cerr << err.what() << '\n';
  return 1;
}
