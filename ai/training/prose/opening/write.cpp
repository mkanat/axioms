// The opening sequence is cut at the request. Prior and later paragraph
// words are never involved in an alignment of that request.
#include "ballots.hpp"
#include <atomic>
#include <thread>

using namespace opening;
using Positions = std::vector<Id>;

struct Ends {
  Span left, right;
  bool operator==(const Ends &a) const {
    return std::ranges::equal(left, a.left) &&
           std::ranges::equal(right, a.right);
  }
};
struct EndsHash {
  size_t operator()(Ends x) const {
    size_t h = 11;
    for (Id v : x.left)
      h = h * 1000003 + v;
    for (Id v : x.right)
      h = h * 1000003 + v;
    return h;
  }
};
struct Cluster {
  Positions requests, sites;
};

struct Extend {
  // If either end can grow one more position, at least one must grow in
  // every winning site. Skipping sites that match neither is then exact.
  std::unordered_map<Id, Positions> left, right;
  Positions empty;
  void index(const Study &s, Span sites, Id b, Id c) {
    for (Id p : sites) {
      auto d = s.records[p].middle(s.train);
      if (d.size() == b + c)
        empty.push_back(p);
      else {
        left[d[b]].push_back(p);
        right[d[d.size() - 1 - c]].push_back(p);
      }
    }
  }
  static Span read(const std::unordered_map<Id, Positions> &m, Id k) {
    auto it = m.find(k);
    return it == m.end() ? Span{} : Span(it->second);
  }
  Span candidates(Span p, Id b, Id c, Positions &storage) const {
    if (p.size() == b + c)
      return empty;
    auto a = read(left, p[b]), z = read(right, p[p.size() - 1 - c]);
    if (a.empty())
      return z;
    if (z.empty())
      return a;
    storage.clear();
    std::set_union(a.begin(), a.end(), z.begin(), z.end(),
                   std::back_inserter(storage));
    return storage;
  }
};
struct Reuse {
  // For a fixed pair of anchors assignments with the same P and width
  // use the same votes, even when the actual opening X differs.
  std::optional<Pair> literal;
  std::optional<Pair> moving[width_limit + 1];
  std::optional<Choice> earlier[width_limit + 1];
};
struct Writer {
  const Study &s;
  std::span<const Query> trials;
  std::vector<Result> &out;
  std::vector<Positions> &tied;

  void evaluate(Cluster &g) const {
    auto &positions = g.sites;
    const auto info = stats(s, positions);
    auto q = trials[g.requests.front()];
    Id b = q.b, c = q.c;
    // Compute a secondary index only for costly groups. It changes no
    // decisions. A group that admits no extension retains all its sites.
    bool indexed = positions.size() * g.requests.size() > 20000;
    Extend index;
    if (indexed)
      index.index(s, positions, b, c);
    Reuse saved;
    Positions pool, subset;
    std::sort(g.requests.begin(), g.requests.end(), [&](Id u, Id v) {
      auto a = trials[u], b = trials[v];
      if (a.w != b.w)
        return a.w < b.w;
      return std::ranges::lexicographical_compare(s.middle(a), s.middle(b));
    });
    Span prior;
    Result prev{};
    Id last = missing;
    for (Id k : g.requests) {
      auto x = trials[k];
      if (info.repeats != x.repeat)
        throw std::runtime_error("Changed frame support");
      auto p = s.middle(x);
      if (x.w == prev.x.w && std::ranges::equal(p, prior)) {
        out[k] = prev;
        out[k].x = x;
        if (!tied.empty())
          tied[k] = tied[last];
        continue;
      }
      auto &v = out[k];
      v.x = x;
      v.original = info;
      if (!saved.earlier[x.w])
        saved.earlier[x.w] = count(s, positions, x.w, false).whole;
      v.earlier = *saved.earlier[x.w];
      Span range =
          indexed ? index.candidates(p, b, c, subset) : Span(positions);
      std::pair<bool, Id> best{false, b + c};
      pool.clear();
      // Here every site already agrees on B and C. The first component
      // of the comparison gives an exact P unconditional priority.
      for (Id id : range) {
        auto candidate = fit(p, s.records[id].middle(s.train), b, c);
        if (candidate > best) {
          best = candidate;
          pool.clear();
        }
        if (candidate == best)
          pool.push_back(id);
      }
      v.exact = best.first;
      v.L = best.second;
      if (range.empty() || pool.size() == positions.size()) {
        if (!saved.literal)
          saved.literal = count(s, positions, 0, true);
        if (!saved.moving[x.w])
          saved.moving[x.w] = count(s, positions, x.w, true);
        v.literal = *saved.literal;
        v.moving = *saved.moving[x.w];
        v.first = positions.front();
        v.retained = info;
      } else {
        if (pool.empty())
          throw std::runtime_error("Empty vote");
        v.first = pool.front();
        v.retained = stats(s, pool);
        v.literal = count(s, pool, 0, true);
        v.moving = count(s, pool, x.w, true);
      }
      // A separate test asks about positions strictly inside the
      // remaining interval. Keep all voters for those tied choices.
      if (!tied.empty() && v.moving.whole.tie && v.L < p.size() &&
          b + 3 < p.size())
        tied[k] = range.empty() ? positions : pool;
      last = k;
      prev = v;
      prior = p;
    }
  }
  void same_lengths(Span members) const {
    auto a = trials[members.front()];
    Id b = a.b, c = a.c;
    std::unordered_map<Ends, Cluster, EndsHash> groups;
    for (Id i : members) {
      Span p = s.middle(trials[i]);
      groups[Ends{p.first(b), p.last(c)}].requests.push_back(i);
    }
    Id first = s.frames[a.frame].first;
    auto sites = s.pool(a.frame);
    if (b == 2 && c == 3 && groups.size() == 1) {
      auto &positions = groups.begin()->second.sites;
      for (Id j = 0; j < sites.size(); ++j)
        if (sites[j].tier <= s.tier)
          positions.push_back(first + j);
    } else {
      for (Id j = 0; j < sites.size(); ++j) {
        auto y = sites[j];
        if (y.tier > s.tier || y.cut - y.w < b + c)
          continue;
        auto d = y.middle(s.train);
        auto z = groups.find(Ends{d.first(b), d.last(c)});
        if (z != groups.end())
          z->second.sites.push_back(first + j);
      }
    }
    for (auto &[ends, g] : groups)
      evaluate(g);
  }
  void run(Id workers) const {
    Positions order, changes;
    for (Id i = 0; i < trials.size(); ++i)
      order.push_back(i);
    std::sort(order.begin(), order.end(), [&](Id i, Id j) {
      auto x = trials[i], y = trials[j];
      if (x.frame != y.frame)
        return earlier(s, x, y);
      return std::tie(x.b, x.c) < std::tie(y.b, y.c);
    });
    for (Id i = 0; i < order.size(); ++i) {
      if (i) {
        auto x = trials[order[i - 1]], y = trials[order[i]];
        if (x.frame == y.frame && x.b == y.b && x.c == y.c)
          continue;
      }
      changes.push_back(i);
    }
    std::cout << "anchor_groups " << changes.size() << "\n";
    changes.push_back(order.size());
    std::atomic<size_t> next{};
    std::vector<std::jthread> threads;
    for (Id j = 0; j < workers; ++j)
      threads.emplace_back([&]() {
        for (;;) {
          size_t i = next++;
          if (i + 1 >= changes.size())
            break;
          same_lengths(
              Span(order).subspan(changes[i], changes[i + 1] - changes[i]));
          if ((i + 1) % 20000 == 0)
            std::cerr << "Votes " << i + 1 << " / " << changes.size() - 1
                      << "\n";
        }
      });
  }
};
int main(int argc, char **argv) try {
  require(argc == 9,
          "Expected root destination split tier input output workers ties");
  std::cout << std::unitbuf;
  Study s({argv[1], argv[3]}, argv[2], std::stoul(argv[4]));
  File<Query> selected(argv[5]);
  std::vector<Result> outcomes(selected.size());
  Id n = std::stoul(argv[7]);
  require(n >= 1 && n <= 4, "Invalid worker count");
  std::vector<Positions> tied(s.tier == strict ? selected.size() : 0);
  Writer{s, selected.view(), outcomes, tied}.run(n);
  if (s.tier == strict) {
    Binary ties(argv[8]);
    for (Id i = 0; i < tied.size(); ++i)
      if (!tied[i].empty()) {
        const auto &v = outcomes[i];
        if (tied[i].size() != v.retained.n || tied[i].front() != v.first)
          throw std::runtime_error("Tied voter count changed");
        ties.add(v.x.number);
        ties.add(v.retained.n);
        for (Id p : tied[i])
          ties.add(p);
      }
    ties.close();
  }
  Binary ledger(argv[6]);
  Count sites = 0, kept = 0, exact = 0, moved = 0;
  for (auto &a : outcomes) {
    if (!a.x.w || !a.retained.n)
      throw std::runtime_error("Missing answer");
    ledger.add(a);
    sites += a.original.n;
    kept += a.retained.n;
    exact += a.exact;
    moved += s.records[a.moving.whole.first].step < horizon;
  }
  ledger.close();
  std::cout << "openings " << outcomes.size() << "\nshared_sites " << sites
            << "\nretained_sites " << kept << "\nexact " << exact
            << "\nreturns " << moved << "\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << "\n";
  return 1;
}
