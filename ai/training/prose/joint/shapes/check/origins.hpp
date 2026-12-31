// Check which endings are observed from one through five visible words. Save
// the next columns as they pass for exact ballots with at most 256 sites.
#pragma once
#include <array>
#include <cstdint>
#include <fstream>
#include <stdexcept>
#include <vector>

namespace origins {
using Id = std::uint32_t;
using Words = std::array<Id, 5>;
struct Opening {
  Id request;
  Words visible;
};

inline std::vector<Opening> read(const char *path) {
  std::ifstream f(path);
  if (!f)
    throw std::runtime_error("No openings");
  std::vector<Opening> result;
  Opening x{};
  while (f >> x.request) {
    for (auto &word : x.visible)
      if (!(f >> word) || !word)
        throw std::runtime_error("Bad visible word");
    result.push_back(x);
  }
  if (!f.eof())
    throw std::runtime_error("Invalid opening");
  return result;
}

struct Site {
  Id position;
  std::array<Id, 6> after{};
};
struct Ending {
  Id occurrences = 0;
  std::vector<Site> sites;
};
struct Path {
  Id request;
  Words indices{};
};

class Ballots {
  std::vector<Ending> endings;
  std::vector<Id> step;
  Id stride = 0;
  std::vector<Path> queries;

public:
  void setup(Id width) {
    stride = width;
    endings.emplace_back();
    step.resize(stride);
  }

  void ask(Id request, const Words &left) {
    Path result{request};
    Id node = 0;
    for (Id i = 0; i < 5; ++i) {
      auto cell = node * stride + left[4 - i];
      if (!step[cell]) {
        step[cell] = endings.size();
        endings.emplace_back();
        step.resize(step.size() + stride);
      }
      node = step[cell];
      result.indices[i] = node;
    }
    queries.push_back(result);
  }

  void observe(const Words &prior, Id position, const Id *reply) {
    Id node = 0;
    for (auto label : prior) {
      node = step[node * stride + label];
      if (!node)
        break;
      auto &e = endings[node];
      if (++e.occurrences <= 256) {
        Site s{position};
        for (Id j = 0; j < 6 && reply[j]; ++j)
          s.after[j] = reply[j];
        e.sites.push_back(s);
      }
    }
  }

  void write(const char *path) const {
    std::ofstream f(path);
    for (auto &q : queries) {
      Id width = 5;
      while (width && !endings[q.indices[width - 1]].occurrences)
        --width;
      auto &e = endings[width ? q.indices[width - 1] : 0];
      f << q.request << ' ' << width << ' ' << e.occurrences << '\n';
      if (width < 5 && e.occurrences <= 256)
        for (auto &s : e.sites) {
          f << s.position;
          for (auto y : s.after)
            f << ' ' << y;
          f << '\n';
        }
    }
    f.close();
    if (!f)
      throw std::runtime_error("Cannot write observations");
  }
};
} // namespace origins
