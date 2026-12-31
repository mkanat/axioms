// Each matching article votes for its entire short row. The counter accepts
// the exact sequence key, without any use of new descriptions or page IDs.
#include "../../prose/position.hpp"
#include <iostream>
#include <unordered_map>
#include <vector>

using namespace prose;
namespace {

struct Shape {
  Id length, first, second, previous, last, letter;
};
static_assert(sizeof(Shape) == 6 * sizeof(Id));
using Key = std::array<Id, 3>;
struct Hash {
  size_t operator()(const Key &k) const {
    return (size_t(k[0]) * 2654435761 + k[1]) * 2654435761 + k[2];
  }
};
enum Policy {
  common,
  length,
  first,
  last,
  letter,
  head,
  tail,
  edges,
  both_width,
  policies
};
using Choices = std::array<Id, policies>;
constexpr std::array back{common, common, common, common, common,
                          first,  letter, letter, edges};

Key at(const Shape &s, Id chosen) {
  switch (chosen) {
  case common:
    return {};
  case length:
    return {s.length};
  case first:
    return {s.first};
  case last:
    return {s.last};
  case letter:
    return {s.letter};
  case head:
    return {s.first, s.second};
  case tail:
    return {s.previous, s.last};
  case edges:
    return {s.first, s.letter};
  case both_width:
    return {s.first, s.letter, s.length};
  default:
    throw std::logic_error("No such comparison");
  }
}

struct Vote {
  Id group, label, article;
  auto operator<=>(const Vote &) const = default;
};
struct Winner {
  Id n = 0, label = 0, article = missing;
  void consider(Vote v, Id votes) {
    if (votes > n || (votes == n && v.article < article)) {
      n = votes;
      label = v.label;
      article = v.article;
    }
  }
};
class Election {
  std::unordered_map<Key, Id, Hash> index;
  std::vector<Vote> votes;
  std::vector<Winner> best;

public:
  Election(const File<Shape> &train, const File<Shape> &requests, Span labels,
           Id method) {
    for (const auto &s : requests.view())
      index.try_emplace(at(s, method), index.size());
    best.resize(index.size());
    votes.reserve(train.size());
    for (Id i = 0; i < train.size(); ++i) {
      if (!labels[i] || !train[i].length)
        continue;
      auto found = index.find(at(train[i], method));
      if (found != index.end())
        votes.push_back({found->second, labels[i], i});
    }
    std::ranges::sort(votes);
    for (Id i = 0, z = 0; i < votes.size(); i = z) {
      z = i + 1;
      while (z < votes.size() && votes[z].group == votes[i].group &&
             votes[z].label == votes[i].label)
        ++z;
      best[votes[i].group].consider(votes[i], z - i);
    }
  }
  Id answer(const Key &key) const { return best.at(index.at(key)).label; }
};

} // namespace

int main(int argc, char **argv) try {
  require(argc == 5,
          "Expected training shapes, classes, prompt shapes and output");
  File<Shape> train(argv[1]), queries(argv[3]);
  File<Id> labels(argv[2]);
  require(train.size() && train.size() == labels.size(), "Misaligned training");
  std::vector<Choices> choices(queries.size());
  for (Id k = 0; k < policies; ++k) {
    Election poll(train, queries, labels.view(), k);
    for (Id i = 0; i < queries.size(); ++i) {
      auto word = poll.answer(at(queries[i], k));
      choices[i][k] = word ? word : choices[i][back[k]];
      require(choices[i][k], "No training rows");
    }
  }
  Binary out(argv[4]);
  for (auto &r : choices)
    out.add(r);
  out.close();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
