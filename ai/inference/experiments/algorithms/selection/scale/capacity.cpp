// Linux capacity check for two fixed synthetic inputs. Never form a square
// array.
#include "../gpu/search/index.cpp"
#include <chrono>
#include <iostream>
#include <string>
#include <sys/resource.h>

using Clock = std::chrono::steady_clock;
constexpr U copies = 164, labels = 6119, records = 34691, batch = 3000;
constexpr U links = 999999, max_entries = 8000000;

struct Input {
  std::vector<int32_t> facts;
  V triples, expected;
  void add(U p, U a, U b, U mask) {
    triples.insert(triples.end(), {p, a, b});
    expected.push_back(mask);
  }
  bool words() {
    std::vector<int32_t> base((records + batch) * 4);
    for (auto &v : base)
      if (!(std::cin >> v))
        return false;
    facts.resize(records * copies * 4);
    for (U k = 0; k < copies; ++k) {
      for (U i = 0; i < records * 4; ++i)
        facts[records * 4 * k + i] =
            base[i] + (i % 4 == 3 ? 0 : int32_t(k * labels));
      for (U j = records * 4; j < base.size(); j += 4)
        add(k * labels + base[j], k * labels + base[j + 1],
            k * labels + base[j + 2], base[j + 3]);
    }
    return true;
  }
  void chain() {
    facts.resize(links * 4);
    for (U i = 0; i < links; ++i) {
      facts[4 * i] = 0;
      facts[4 * i + 1] = i + 1;
      facts[4 * i + 2] = i + 2;
      facts[4 * i + 3] = -1;
    }
    add(0, 1, links + 1, 1);
    add(0, links + 1, 1, 4);
  }
};

// Keep the strict successors of each group in a compact, sorted array.
// Abort the construction if its fixed budget is exhausted.
struct Lists {
  V offsets, ids;
  bool prepare(const Index &g) {
    U n = g.limit.size();
    offsets.resize(n + 1);
    ids.reserve(max_entries);
    V seen(n);
    for (U i = 1; i < n; ++i) {
      auto visit = [&](U u) {
        for (U k = g.offset[u]; k < g.offset[u + 1]; ++k) {
          U v = g.edges[k];
          if (seen[v] != i) {
            if (ids.size() == max_entries)
              return false;
            ids.push_back(v);
            seen[v] = i;
          }
        }
        return true;
      };
      if (!visit(i))
        return false;
      for (U j = offsets[i]; j < ids.size(); ++j)
        if (!visit(ids[j]))
          return false;
      offsets[i + 1] = ids.size();
      std::sort(ids.begin() + offsets[i], ids.end());
    }
    return true;
  }
  U answer(U a, U b) const {
    if (!a || !b)
      return 7;
    if (a == b)
      return 2;
    U i = std::min(a, b), j = std::max(a, b);
    return std::binary_search(ids.begin() + offsets[i],
                              ids.begin() + offsets[i + 1], j)
               ? (a < b ? 1 : 4)
               : 7;
  }
};

int main(int argc, char **argv) {
  // Also run each case under an external timeout.
  constexpr rlim_t cap = 2ULL << 30;
  rlimit bounds{};
  if (getrlimit(RLIMIT_AS, &bounds))
    return 1;
  bounds.rlim_cur = std::min(bounds.rlim_cur, cap);
  if (setrlimit(RLIMIT_AS, &bounds))
    return 1;
  if (argc != 2)
    return 2;
  std::string mode = argv[1];
  Input in;
  if (mode == "chain")
    in.chain();
  else if ((mode != "words" && mode != "lists") || !in.words())
    return 2;
  Index g;
  Lists lists;
  auto start = Clock::now();
  if (!g.build(in.facts.data(), in.facts.size() / 4))
    return 3;
  auto graph = Clock::now();
  if (mode == "lists" && !lists.prepare(g))
    return 4;
  auto built = Clock::now();
  U n = in.expected.size();
  V ids(2 * n), answers(n);
  encode(&g, n, in.triples.data(), ids.data());
  if (mode == "lists") {
    for (U i = 0; i < n; ++i)
      answers[i] = lists.answer(ids[2 * i], ids[2 * i + 1]);
  } else
    search(&g, n, ids.data(), answers.data(), false);
  auto done = Clock::now();
  if (answers != in.expected)
    return 5;
  rusage stats{};
  if (getrusage(RUSAGE_SELF, &stats))
    return 6;
  auto ns = [](auto dt) {
    return std::chrono::duration_cast<std::chrono::nanoseconds>(dt).count();
  };
  std::cout << mode << ',' << in.facts.size() / 4 << ',' << g.id.size() << ','
            << g.limit.size() - 1 << ',' << g.edges.size() << ','
            << lists.ids.size() << ',' << n << ',' << ns(graph - start) << ','
            << ns(built - graph) << ',' << ns(done - built) << ','
            << stats.ru_maxrss << '\n';
}
