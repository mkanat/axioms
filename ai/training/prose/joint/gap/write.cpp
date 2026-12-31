// Read only the literal width and visible positions for the current row.
#include "match.hpp"
#include <chrono>
#include <iostream>
#include <thread>

namespace {
using namespace gap;

struct Counts {
  Wide n = 0, ready = 0, sites = 0, active = 0;
  std::array<Wide, kinds> methods{};
  void add(const Counts &b) {
    n += b.n;
    ready += b.ready;
    sites += b.sites;
    active += b.active;
    for (Id k = 0; k < kinds; ++k)
      methods[k] += b.methods[k];
  }
  void report() const {
    std::cout << n << " cuts, " << ready << " searched, " << sites
              << " posting visits, " << active << " with any vote\n";
    for (Id k = 0; k < kinds; ++k)
      std::cout << names[k] << ' ' << methods[k] << '\n';
  }
};

struct Key {
  Id a, b, c;
  auto operator<=>(const Key &) const = default;
};

// Repeated words, pairs and triples can reuse the same posting intervals.
class Cache {
  struct Entry {
    Key key{};
    Groups sets{};
  };
  std::vector<Entry> data;
  Access lookup;

public:
  Cache(Span text, Span counts, Span positions)
      : data(1u << 19), lookup(text, counts, positions) {}
  Groups ending(Span prefix) {
    Id n = prefix.size();
    Key key{prefix.back(), n > 1 ? prefix[n - 2] : 0,
            n > 2 ? prefix[n - 3] : 0};
    Id k = (key.a * 33331u + key.b) * 33331u + key.c;
    Entry &entry = data[(k * 0x9e3779b1u) >> 13];
    if (key != entry.key) {
      entry.key = key;
      entry.sets = lookup.ending(prefix);
    }
    return entry.sets;
  }
};

struct SourceData {
  Text train, prompt;
  File<Id> offsets, positions;
  File<Literal> one;
  explicit SourceData(Source s)
      : train(s.index()), prompt(s.target()), offsets(s.index() / "counts"),
        positions(s.index() / "positions"), one(s.table("literal", "one")) {
    require(prompt.tokens() == one.size(), "Mismatch in request count");
  }
  void run(Id begin, Id end, Path dir, Counts &stats) const {
    Search search(train.words.view());
    Cache cache(train.words.view(), offsets.view(), positions.view());
    Binary out(dir / "forecasts"), widths(dir / "widths");
    Recent recent;
    for (Id row = begin; row < end; ++row) {
      auto words = prompt.row(row);
      for (Id cut = 1; cut <= words.size(); ++cut) {
        auto prefix = words.first(cut);
        Id i = prompt.starts[row] + cut - row - 3;
        Id w = one[i].width;
        recent.add(cache.ending(prefix));
        auto work = plan(recent, w, cut);
        ++stats.n;
        widths.add(uint8_t(work.lower));
        if (!work.lower)
          continue;
        ++stats.ready;
        stats.sites += work.projection.cost();
        auto r = search.write(i, prefix, w, work);
        bool active = false;
        for (Id j = 0; j < kinds; ++j)
          if (r.choices[j].n) {
            ++stats.methods[j];
            active = true;
          }
        if (active) {
          out.add(r);
          ++stats.active;
        }
      }
    }
    out.close();
    widths.close();
  }
  void run(Path dir, Id count) const {
    auto start = std::chrono::steady_clock::now();
    std::vector<std::jthread> workers;
    std::vector<Counts> totals(count);
    for (Id j = 0; j < count; ++j) {
      Path part = dir / std::to_string(j);
      std::filesystem::create_directory(part);
      Id a = Wide(j) * prompt.rows() / count,
         b = Wide(j + 1) * prompt.rows() / count;
      workers.emplace_back([&, part, j, a, b] { run(a, b, part, totals[j]); });
    }
    workers.clear();
    Counts result;
    for (auto &n : totals)
      result.add(n);
    result.report();
    auto elapsed =
        std::chrono::duration<double>(std::chrono::steady_clock::now() - start);
    std::cout << elapsed.count() << " seconds\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected base split directory workers");
  Id workers = std::stoul(argv[4]);
  require(workers && workers <= 8, "One to eight workers");
  SourceData({argv[1], argv[2]}).run(argv[3], workers);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
