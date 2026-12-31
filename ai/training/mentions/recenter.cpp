// A proposed phrase becomes an origin. Does it help to continue reading
// positions from another set of pages beyond the inferred right edge?
#include "votes.hpp"

constexpr Id Keep = 2 * MaxPages;

struct Heap {
  Id last = 0;
  std::vector<Site> data;
  // A fixed permutation of page ranks unrelated to the midpoint schedule.
  static Id priority(Id page) { return page * 2654435761u; }
  static bool earlier(const Site &a, const Site &b) {
    return priority(a.page) < priority(b.page);
  }
  void add(Row r, Id i, Location loc) {
    if (loc.page == last)
      return;
    last = loc.page;
    if (data.size() == Keep) {
      if (priority(loc.page) > priority(data.front().page))
        return;
      std::pop_heap(data.begin(), data.end(), earlier);
      data.pop_back();
    }
    Site s;
    s.page = loc.page;
    s.row = loc.row;
    s.start = i - 1;
    for (Id j = 0; j < Ahead && r[i + 1 + j]; j++)
      s.next[j] = r[i + 1 + j];
    data.push_back(s);
    std::push_heap(data.begin(), data.end(), earlier);
  }
  std::vector<Site> select(const Text &exclude) const {
    std::vector<Site> v;
    for (auto s : data) {
      if (!std::binary_search(exclude.begin(), exclude.end(), s.page))
        v.push_back(s);
      if (v.size() == MaxPages)
        break;
    }
    return v;
  }
};

struct Trial {
  Id point, phrase, last, literal;
  Text exclude;
};

Site choose(PoolView pool, Id n) {
  if (!n)
    return {};
  Votes v(n);
  std::iota(v.begin(), v.end(), 0);
  // Plurality resolves equal counts by the index in this view.
  std::vector<Site> ordered(pool.begin(), pool.begin() + n);
  std::sort(ordered.begin(), ordered.end(),
            [](const Site &a, const Site &b) { return a.page < b.page; });
  return ordered[column(ordered, v)];
}

struct Transfer {
  Id point, n, m;
  Site phrase, last, short_origin, long_origin;
};
static_assert(sizeof(Transfer) == 51 * sizeof(Id));

struct Study {
  Paths path;
  Text ids;
  std::vector<Heap> heaps{{}};
  std::vector<Trial> trials;
  Study(Id max_word, size_t limit) : path(max_word, limit) {}
  // Reverse the origins and share paths for common suffixes.
  Id group(Id node) {
    if (node >= ids.size())
      ids.resize(node + 1);
    Id &g = ids[node];
    if (!g) {
      g = heaps.size();
      heaps.emplace_back();
    }
    return g;
  }
  void requests(const std::string &dir, const std::vector<Answers> &cast) {
    auto text = read<Id>(dir + "/text");
    auto requests = read<Request>(dir + "/requests");
    auto pools = read<Pool>(dir + "/pools");
    auto sites = read<Site>(dir + "/sites");
    for (Id i = 0; i < requests.size(); i++) {
      auto c = cast[i].alternatives[Lead];
      if (!c.extra || c.extra >= Horizon)
        continue;
      auto q = requests[i];
      auto p = pools[q.group];
      const Site &s = sites[p.first + c.site];
      Trial t{i, 0, 0, 0, {}};
      Id node = 0;
      for (Id j = c.extra; j > 0; j--) {
        node = path.insert(node, s.next[j - 1]);
        if (j == c.extra)
          t.last = group(node);
      }
      for (Id j = 0; j < q.width; j++) {
        node = path.insert(node, text[i - j]);
        if (j + 1 == q.fragment)
          t.phrase = group(node);
      }
      t.literal = group(node);
      for (Id j = 0; j < p.n; j++)
        t.exclude.push_back(sites[p.first + j].page);
      if (!t.phrase || !std::is_sorted(t.exclude.begin(), t.exclude.end()))
        throw std::runtime_error("Incomplete exclusions");
      trials.push_back(std::move(t));
    }
    std::cerr << trials.size() << " prompts, " << heaps.size() - 1
              << " fresh origins\n";
  }
  void process(Row r, Location loc) {
    for (Id i = 1; i + 1 < r.size(); i++) {
      Id node = 0;
      for (Id j = 0; j < Width + Horizon - 1; j++) {
        node = path.get(node, r[i - j]);
        if (!node)
          break;
        if (node < ids.size() && ids[node])
          heaps[ids[node]].add(r, i, loc);
      }
    }
  }
  void results(const std::string &dir) {
    for (auto &h : heaps)
      std::sort_heap(h.data.begin(), h.data.end(), Heap::earlier);
    std::vector<Transfer> out;
    for (const auto &t : trials) {
      auto a = heaps[t.phrase].select(t.exclude);
      auto b = heaps[t.last].select(t.exclude);
      auto c = heaps[t.literal].select(t.exclude);
      if (a.size() > b.size() || a.size() < c.size())
        throw std::runtime_error("Nested page counts inconsistent");
      Id n = a.size(), m = c.size();
      out.push_back({t.point, n, m, choose(a, n), choose(b, n), choose(a, m),
                     choose(c, m)});
    }
    write(dir + "/transfer", out);
  }
};

int main(int argc, char **argv) {
  if (argc < 4)
    throw std::runtime_error("Expected root, split and training indices");
  std::string dir = argv[2];
  auto cast = read<Answers>(dir + "/cast");
  size_t n = std::count_if(cast.begin(), cast.end(), [](auto &s) {
    Id k = s.alternatives[Lead].extra;
    return k > 0 && k < Horizon;
  });
  Study study(read<uint8_t>(std::string(argv[1]) + "/letters").size(),
              n * (Width + Horizon));
  study.requests(dir, cast);
  cast.clear();
  cast.shrink_to_fit();
  training(argc, argv, [&](Row r, Location loc) { study.process(r, loc); });
  study.results(dir);
}
