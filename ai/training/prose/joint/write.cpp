// Group openings by anchor ID, never by anything to the right of the cut.
// The full forecast for a request can be obtained in isolation via Search.
#include "joint.hpp"
#include <chrono>
#include <iostream>
#include <thread>
#include <tuple>

namespace {
using namespace joint_writer;
struct Job {
  Id x, d, request, row;
};

struct Index {
  Text train, openings;
  File<Id> offsets, positions;
  File<Literal> literal;

  explicit Index(Source s)
      : train(s.index()), openings(s.target()), offsets(s.index() / "counts"),
        positions(s.index() / "positions"), literal(s.table("literal", "one")) {
    require(offsets.size() > 1 &&
                offsets[offsets.size() - 1] == positions.size() &&
                literal.size() == openings.tokens(),
            "Inconsistent position tables");
  }

  std::vector<Job> choose_origins() const {
    std::vector<Job> jobs;
    for (Id r = 0; r < openings.rows(); ++r) {
      auto words = openings.row(r);
      Id request = openings.starts[r] - r - 2;
      for (Id i = 1; i <= words.size(); ++i, ++request) {
        auto anchor = choose(visible(words.first(i)), offsets.view(),
                             literal[request].width);
        if (anchor.x)
          jobs.push_back({anchor.x, anchor.d, request, r});
      }
    }
    return jobs;
  }

  Span prompt(Job j) const {
    auto n = j.request + j.row + 3 - openings.starts[j.row];
    return openings.row(j.row).first(n);
  }

  void write(Path out, Id threads) const {
    auto start = std::chrono::steady_clock::now();
    auto jobs = choose_origins();
    std::vector<Id> order(jobs.size());
    for (Id i = 0; i < order.size(); ++i)
      order[i] = i;
    std::sort(order.begin(), order.end(), [&](Id a, Id b) {
      return std::tie(jobs[a].x, a) < std::tie(jobs[b].x, b);
    });
    Long uses = 0, origins = 0;
    Id distinct = 0;
    for (Id i = 0; i < order.size(); ++i) {
      Id x = jobs[order[i]].x;
      Id n = offsets[x + 1] - offsets[x];
      uses += n;
      if (i == 0 || jobs[order[i - 1]].x != x) {
        origins += n;
        ++distinct;
      }
    }
    std::cout << openings.tokens() << " cuts, " << jobs.size() << " aligned, "
              << distinct << " anchors, " << origins << " occurrences, " << uses
              << " rows to compare\n"
              << std::flush;
    std::vector<Row> answers(order.size());
    std::vector<std::jthread> workers;
    for (Id i = 0; i < threads; ++i)
      workers.emplace_back([&, i] {
        Search search;
        Id prev = 0;
        for (size_t k = i * order.size() / threads;
             k < (i + 1) * order.size() / threads; ++k) {
          auto n = order[k];
          auto j = jobs[n];
          if (prev != j.x) {
            prev = j.x;
            search.align(train.words.view(),
                         positions.view().subspan(
                             offsets[j.x], offsets[j.x + 1] - offsets[j.x]),
                         j.x);
          }
          answers[n] = {j.request, j.d, search.write(visible(prompt(j)), j.d)};
        }
      });
    workers.clear();
    Binary output(out);
    for (auto &a : answers)
      output.add(a);
    output.close();
    auto seconds =
        std::chrono::duration<double>(std::chrono::steady_clock::now() - start);
    std::cout << seconds.count() << " seconds\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected base split output thread_count");
  Id threads = std::stoul(argv[4]);
  require(threads && threads <= 8, "Use one to eight threads");
  Index data({argv[1], argv[2]});
  data.write(argv[3], threads);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
