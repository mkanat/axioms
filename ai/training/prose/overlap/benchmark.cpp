// Compare exact search costs by the placement of specified Masses.
// Only the previous five visible positions are read from the development set.
#include "lookup.hpp"
#include <array>
#include <chrono>
#include <iostream>
#include <map>
#include <vector>

using prose::Id;
using prose::Path;
using prose::Span;
using Clock = std::chrono::steady_clock;
constexpr Id freeMass = prose::missing;
struct Cut {
  Id request, row, page, sparse;
  std::array<Id, 5> visible;
};
static_assert(sizeof(Cut) == 36);

struct Times {
  std::vector<std::size_t> projected, micros;
  std::size_t matches = 0;

  void add(const joint::Lookup &db, Span pattern, bool enumerate,
           std::size_t limit) {
    auto n = db.project(pattern).postings.size();
    projected.push_back(n);
    if (n > limit)
      return;
    auto start = Clock::now();
    if (enumerate)
      matches += db.each(pattern, [](Id) { return true; }, true);
    else
      matches += db.contains(pattern);
    micros.push_back(std::chrono::duration_cast<std::chrono::microseconds>(
                         Clock::now() - start)
                         .count());
  }

  void show(const std::string &name) {
    auto summarize = [](auto &v) {
      if (v.empty()) {
        std::cout << " - - - -";
        return;
      }
      std::sort(v.begin(), v.end());
      std::size_t total = 0;
      for (auto n : v)
        total += n;
      std::cout << " " << v[(v.size() - 1) / 2] << " "
                << v[(v.size() - 1) * 9 / 10] << " " << v.back() << " "
                << total;
    };
    std::cout << name << " " << projected.size();
    summarize(projected);
    std::cout << " " << micros.size();
    summarize(micros);
    std::cout << " " << matches << "\n";
  }
};

int main(int argc, char **argv) try {
  prose::require(argc == 4, "Usage: benchmark ROOT N MAX_POSTINGS");
  Path root = argv[1], index = root / "links" / "index";
  std::size_t count = std::stoull(argv[2]), limit = std::stoull(argv[3]);
  prose::File<Id> text(index / "text"), counts(index / "counts"),
      posts(index / "positions");
  prose::File<Cut> cuts(root / "prose" / "overlap" / "pairs" / "dev" / "cuts");
  joint::Lookup db(text.view(), counts.view(), posts.view());
  std::map<std::string, Times> stats;
  for (auto &q : cuts.view().first(std::min(count, cuts.size()))) {
    const auto &a = q.visible;
    stats["three_adjacent"].add(db, Span(a).last(3), false, limit);
    stats["five_adjacent"].add(db, a, false, limit);
    stats["three_gap_left"].add(
        db, std::array{a[0], freeMass, freeMass, a[3], a[4]}, false, limit);
    stats["three_gap_right"].add(
        db, std::array{a[0], a[1], freeMass, freeMass, a[4]}, false, limit);
    stats["three_two_gaps"].add(
        db, std::array{a[0], freeMass, a[2], freeMass, a[4]}, false, limit);
    for (Id i = 0; i < 4; ++i) {
      for (Id j = i + 1; j < 5; ++j) {
        prose::Reply pattern;
        pattern.fill(freeMass);
        pattern[i] = a[i];
        pattern[j] = a[j];
        stats[j == i + 1 ? "emit_adjacent" : "emit_gapped"].add(
            db, Span(pattern).subspan(i), true, limit);
      }
    }
  }
  std::cout << "pattern queries posts_median posts_p90 posts_max posts_total "
               "timed us_median us_p90 us_max us_total matches\n";
  for (auto &[name, t] : stats)
    t.show(name);
  return 0;
} catch (const std::exception &error) {
  std::cerr << error.what() << '\n';
  return 1;
}
