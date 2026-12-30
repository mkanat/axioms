// Directed reachability between distinct groups in a compiled comparison graph.
// Input groups are already in a topological order. Test Linux x86-64.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <sys/resource.h>
#include <vector>

using U = std::uint32_t;
using V = std::vector<U>;
using Clock = std::chrono::steady_clock;
constexpr U width = 1024, n = width * width, max_ranges = 4;
enum Shape { chain, lanes, grid, ribbon, tree, diamonds, shallow, butterfly };
enum Method { search, one, two, ranges };
constexpr const char *shapes[] = {"chain", "lanes",    "grid",    "ribbon",
                                  "tree",  "diamonds", "shallow", "butterfly"};
constexpr const char *methods[] = {"search", "one", "two", "ranges"};

struct Graph {
  V offsets, edges, limit;
  explicit Graph(Shape shape) : offsets(n + 1), limit(n) {
    edges.reserve(2 * n);
    for (U u = 0; u < n; ++u) {
      offsets[u] = edges.size();
      auto add = [&](U v) {
        if (v < n)
          edges.push_back(v);
      };
      switch (shape) {
      case chain:
        add(u + 1);
        break;
      case lanes: // Interleaved even and odd chains with a common sink.
        if (u != n - 1)
          add(std::min(u + 2, n - 1));
        break;
      case grid:
        if (u % width + 1 < width)
          add(u + 1);
        add(u + width);
        break;
      case ribbon:
        add(u + width);
        if (u % width + 1 < width)
          add(u + width + 1);
        break;
      case shallow:
        add(u + n / 2);
        add(u + n / 2 + 1);
        break;
      case butterfly: {
        U a = u + width, b = a ^ (1u << ((u / width) % 10));
        add(std::min(a, b));
        add(std::max(a, b));
        break;
      }
      case tree:
        add(2 * u + 1);
        add(2 * u + 2);
        break;
      case diamonds:
        if (u % 3 == 0 || u % 3 == 2)
          add(u + 1);
        if (u % 3 != 2)
          add(u + 2);
        break;
      }
    }
    offsets[n] = edges.size();
    for (U i = n; i--;) {
      limit[i] = i;
      for (U k = offsets[i]; k < offsets[i + 1]; ++k) {
        U v = edges[k];
        if (v <= i)
          throw std::logic_error("out of order");
        limit[i] = std::max(limit[i], limit[v]);
      }
    }
  }
};

struct Label {
  U finish, first, minimum;
};
struct Frame {
  U vertex, next;
};
using Labels = std::vector<Label>;

// Finish numbers increase as each subtree closes. A vertex reaches every
// vertex finished since it was opened. Earlier visits require a separate test.
Labels label(const Graph &g, bool reverse) {
  Labels labels(n);
  std::vector<Frame> path;
  path.reserve(n);
  U done = 0;
  auto discover = [&](U u) {
    labels[u] = {n, done, n};
    path.push_back({u, 0});
  };
  std::vector<uint8_t> child;
  if (reverse) {
    child.resize(n);
    for (U v : g.edges)
      child[v] = 1;
  }
  for (U i = 0; i < n; ++i) {
    U root = reverse ? n - 1 - i : i;
    if (reverse && child[root])
      continue;
    if (labels[root].finish)
      continue;
    discover(root);
    while (!path.empty()) {
      auto &[u, k] = path.back();
      if (k < g.offsets[u + 1] - g.offsets[u]) {
        U v = g.edges[reverse ? g.offsets[u + 1] - 1 - k : g.offsets[u] + k];
        ++k;
        if (!labels[v].finish)
          discover(v);
      } else {
        auto &l = labels[u];
        l.finish = ++done;
        l.minimum = l.finish;
        for (U i = g.offsets[u]; i < g.offsets[u + 1]; ++i)
          l.minimum = std::min(l.minimum, labels[g.edges[i]].minimum);
        path.pop_back();
      }
    }
  }
  return labels;
}

struct Range {
  U low, high;
};
struct Index {
  Labels primary, secondary;
  V offsets;
  std::vector<Range> spans;
  explicit Index(const Graph &g, Method m) {
    if (m == search)
      return;
    primary = label(g, false);
    if (m == two)
      secondary = label(g, true);
    if (m != ranges)
      return;

    // Prepend rows in decreasing original group order. A missing row
    // has zero length. Every complete row contains its own finish number.
    offsets.resize(n + 1);
    spans.reserve(n);
    for (U u = n; u--;) {
      offsets[u] = offsets[u + 1];
      auto l = primary[u];
      U from = spans.size();
      if (l.minimum == l.first + 1) {
        spans.push_back({l.minimum, l.finish});
      } else {
        // All test graphs have at most two successors.
        if (g.offsets[u + 1] - g.offsets[u] > 2)
          continue;
        std::array<Range, 2 * max_ranges + 1> buf;
        U count = 1;
        buf[0] = {l.finish, l.finish};
        bool missing = false;
        for (U k = g.offsets[u]; k < g.offsets[u + 1]; ++k) {
          U v = g.edges[k];
          if (offsets[v + 1] == offsets[v]) {
            missing = true;
            break;
          }
          for (U j = offsets[v + 1]; j < offsets[v]; ++j)
            buf[count++] = spans[j];
        }
        if (missing)
          continue;
        // Insertion sort bounded scratch space before merging ranges.
        for (U i = 1; i < count; ++i)
          for (U j = i; j > 0 && buf[j].low < buf[j - 1].low; --j)
            std::swap(buf[j], buf[j - 1]);
        for (U i = 0; i < count; ++i) {
          Range x = buf[i];
          if (spans.size() == from || x.low > spans.back().high + 1)
            spans.push_back(x);
          else
            spans.back().high = std::max(spans.back().high, x.high);
        }
        if (spans.size() - from > max_ranges)
          spans.resize(from);
      }
      offsets[u] = spans.size();
    }
  }
  size_t bytes() const {
    return (primary.size() + secondary.size()) * sizeof(Label) +
           offsets.size() * sizeof(U) + spans.size() * sizeof(Range);
  }
};

enum Verdict { yes, no, maybe };
Verdict decide(const Labels &labels, U u, U v) {
  Label l = labels[u];
  U target = labels[v].finish;
  if (target < l.minimum || target > l.finish)
    return no;
  if (target > l.first)
    return yes;
  return maybe;
}
template <Method m>
Verdict check(const Graph &g, const Index &index, U u, U v) {
  if (u == v)
    return yes;
  if (g.limit[u] < v)
    return no;
  if constexpr (m != search) {
    Verdict d = decide(index.primary, u, v);
    if (d != maybe)
      return d;
    if constexpr (m == two)
      return decide(index.secondary, u, v);
    if constexpr (m == ranges) {
      U a = index.offsets[u + 1], b = index.offsets[u];
      if (a < b) {
        U t = index.primary[v].finish;
        for (U i = a; i < b; ++i) {
          Range r = index.spans[i];
          if (t <= r.high)
            return t >= r.low ? yes : no;
        }
        return no;
      }
    }
  }
  return maybe;
}
struct Question {
  U from, to;
  bool expected;
};
struct Workspace {
  V seen = V(n), stack = V(n);
  U stamp = 0;
  template <Method m>
  bool reaches(const Graph &g, const Index &index, U u, U v, U &visited) {
    ++stamp;
    Verdict d = check<m>(g, index, u, v);
    if (d != maybe)
      return d == yes;
    stack[0] = u;
    U top = 1;
    while (top) {
      ++visited;
      U node = stack[--top];
      for (U i = g.offsets[node]; i < g.offsets[node + 1]; ++i) {
        U next = g.edges[i];
        if (next > v)
          break;
        if (seen[next] == stamp)
          continue;
        Verdict r = check<m>(g, index, next, v);
        if (r == yes)
          return true;
        seen[next] = stamp;
        if (r == maybe)
          stack[top++] = next;
      }
    }
    return false;
  }
};

bool oracle(Shape shape, U u, U v) {
  switch (shape) {
  case chain:
    return true;
  case lanes:
    return v == n - 1 || (u % 2 == v % 2);
  case grid:
    return v % width >= u % width;
  case ribbon:
    return v % width >= u % width &&
           v % width - u % width <= v / width - u / width;
  case shallow:
    return v - u == n / 2 || v - u == n / 2 + 1;
  case butterfly: {
    U changed = (u ^ v) % width;
    for (U i = u / width; i < v / width && changed; ++i)
      changed &= ~(1u << (i % 10));
    return !changed;
  }
  case tree:
    while (v > u)
      v = (v - 1) / 2;
    return v == u;
  case diamonds:
    return !(u % 3 == 1 && v == u + 1);
  }
  throw std::logic_error("bad shape");
}

std::vector<Question> make_queries(Shape s, U count, std::mt19937 &rng) {
  std::vector<Question> q;
  while (q.size() < count) {
    U u = rng() % n, v = rng() % n;
    if (u > v)
      std::swap(u, v);
    if (u == v)
      continue;
    if (s == shallow && q.size() % 2 == 0) {
      u = rng() % (n / 2);
      v = u + n / 2;
    }
    if (s == butterfly && q.size() % 2 == 0) {
      u = rng() % (n - 10 * width);
      v = (u / width + 1 + rng() % 9) * width + rng() % width;
    }
    if (s == tree && q.size() % 2 == 0) {
      u = v;
      for (U k = rng() % 6 + 1; k && u; --k)
        u = (u - 1) / 2;
    }
    if (s == diamonds && q.size() % 2 == 0) {
      u = (rng() % (n / 3)) * 3 + 1;
      v = u + 1;
    }
    q.push_back({u, v, oracle(s, u, v)});
  }
  return q;
}
using Batch = std::vector<Question>;
template <Method m>
uint64_t run(Workspace &work, const Graph &g, const Index &index,
             const Batch &q) {
  uint64_t visits = 0;
  for (auto x : q) {
    U visited = 0;
    bool hit = work.reaches<m>(g, index, x.from, x.to, visited);
    if (hit != x.expected)
      throw std::logic_error("oracle disagreement");
    visits += visited;
  }
  return visits;
}

constexpr auto functions =
    std::array{run<search>, run<one>, run<two>, run<ranges>};
auto ns(Clock::duration d) {
  return std::chrono::duration_cast<std::chrono::nanoseconds>(d).count();
}
int main(int argc, char **argv) {
  if (argc != 3)
    return 1;
  int id = std::stoi(argv[1]), rounds = std::stoi(argv[2]);
  if (id < 0 || id >= 8 || rounds < 1 || rounds > 50)
    return 1;
  Shape s = Shape(id);
  Graph g(s);
  Workspace w;
  std::mt19937 rng(46051 + id);
  U count = s == tree || s == shallow ? 32768 : 64;
  std::array<Method, 4> methods_order{search, one, two, ranges};
  std::cout << "graph,block,method,groups,arrows,batch,hits,bytes,complete_"
               "rows,build_ns,query_ns,expanded\n";
  for (int block = -1; block < rounds; ++block) {
    auto q = make_queries(s, count, rng);
    U hits = std::count_if(q.begin(), q.end(),
                           [](Question x) { return x.expected; });
    std::shuffle(methods_order.begin(), methods_order.end(), rng);
    for (Method m : methods_order) {
      auto start = Clock::now();
      Index index(g, m);
      auto built = Clock::now();
      auto visits = functions[m](w, g, index, q);
      auto end = Clock::now();
      U complete = 0;
      if (m == ranges)
        for (U i = 0; i < n; ++i)
          complete += index.offsets[i] != index.offsets[i + 1];
      if (block >= 0)
        std::cout << shapes[s] << ',' << block << ',' << methods[m] << ',' << n
                  << ',' << g.edges.size() << ',' << count << ',' << hits << ','
                  << index.bytes() << ',' << complete << ','
                  << ns(built - start) << ',' << ns(end - built) << ','
                  << visits << '\n';
    }
  }
  rusage stats{};
  if (getrusage(RUSAGE_SELF, &stats))
    return 2;
  std::cerr << shapes[s] << " peak KiB " << stats.ru_maxrss << '\n';
}
