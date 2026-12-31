// The inputs are an unordered multiset, a paragraph and projected training
// rows. No reference words, previous requests or earlier answers are consulted.
#include "evidence.hpp"
#include <iostream>
namespace omission {

enum Rule {
  literal,
  presence,
  inside,
  positioned,
  mirror,
  folded,
  absolute,
  single,
  loose,
  generic,
  backoff,
  repeated,
  other_side,
  either_side,
  pooled,
  combined,
  transfer_if_absent,
  rules
};
constexpr std::array<View, rules> titles{
    "literal",        "presence",         "inside",  "position",
    "mirror",         "unsigned",         "start",   "one",
    "free",           "generic",          "backoff", "weighted",
    "generic_mirror", "generic_unsigned", "pooled",  "combined",
    "exchange"};

struct Support {
  Id anchors = 0, witnesses = 0;
  void add(Id n) {
    anchors += n > 0;
    witnesses += n;
  }
};
using Rank = std::array<Id, 4>;

struct Choice {
  Rank best{};
  Id word = 0, ties = 0;
  void consider(const Dictionary &vocabulary, Id y, Rank score) {
    if (score == Rank{} || score < best)
      return;
    if (score > best) {
      best = score;
      ties = 1;
      word = y;
    } else {
      ++ties;
      if (vocabulary.name(y) < vocabulary.name(word))
        word = y;
    }
  }
};

class Request {
  const Dictionary &vocabulary;
  const Origins &unrestricted;
  const Group &bag;
  std::unordered_map<Id, Sequence> occur;
  std::vector<std::pair<Id, int>> origins;
  std::array<Choice, rules> preferences{};
  Sequence licensed;

  std::array<Support, rules> evidence(Id y, const Sequence &indices) const {
    std::array<Support, rules> out{};
    Id position = indices.front();
    auto from_start = bag.local.read(0, position);
    if (from_start.variable)
      out[absolute].add(from_start.total);
    for (auto [a, p] : origins) {
      if (a == y)
        continue;
      int distance = int(position) - p;
      auto forward = bag.local.read(a, distance);
      auto backward = bag.local.read(a, -distance);
      auto both = forward.merge(backward);
      auto any = unrestricted.read(a, distance);
      auto flipped = unrestricted.read(a, -distance);
      auto either = any.merge(flipped);
      auto all = unrestricted.read(0, distance);
      if (flipped.variable)
        out[other_side].add(flipped.total);
      if (either.variable)
        out[either_side].add(either.total);
      if (all.variable)
        out[pooled].add(all.total);
      if (forward.variable) {
        out[positioned].add(forward.total);
        out[repeated].add(forward.weighted);
      }
      if (backward.variable)
        out[mirror].add(backward.total);
      if (both.variable)
        out[folded].add(both.total);
      if (any.variable)
        out[generic].add(any.total);
      out[single].add(forward.total);
      Id greatest = 0;
      for (Id j : indices) {
        auto here = bag.local.read(a, int(j) - p);
        if (here.variable)
          greatest = std::max(greatest, here.total);
      }
      out[loose].add(greatest);
    }
    out[backoff] = bag.total ? out[positioned] : out[generic];
    return out;
  }
  void consider(Id y, const Sequence &indices, const Literal &observation) {
    bool present = !indices.empty();
    auto signals =
        present ? evidence(y, indices) : std::array<Support, rules>{};
    if (present && signals[positioned].anchors)
      licensed.push_back(indices.front());
    if (present && observation.article.n)
      signals[inside].anchors = 1;
    for (Id j = 0; j < combined; ++j) {
      auto &usage =
          j == repeated ? observation.occurrence : observation.article;
      Id agree = j == literal ? 0 : usage.agree(present);
      preferences[j].consider(
          vocabulary, y,
          {signals[j].anchors, signals[j].witnesses, agree, usage.n});
    }
  }

public:
  Request(const Memory &records, const Question &q)
      : vocabulary(records.vocabulary), unrestricted(records.any_bag),
        bag(records.groups[q.bag]) {
    for (Id i = 0; i < q.paragraph.size(); ++i)
      occur[q.paragraph[i]].push_back(i + 1);
    Id previous = 0;
    for (Id a : q.known) {
      if (a != previous && occur.contains(a))
        origins.emplace_back(a, occur.at(a).front());
      previous = a;
    }
    for (auto &[y, indices] : occur) {
      auto it = bag.fills.find(y);
      consider(y, indices, it == bag.fills.end() ? Literal{} : it->second);
    }
    for (auto &[x, observer] : bag.fills)
      if (!occur.contains(x))
        consider(x, {}, observer);
    std::ranges::sort(licensed);
    preferences[combined] =
        bag.total ? preferences[inside] : preferences[generic];
    preferences[transfer_if_absent] =
        (bag.total && !preferences[inside].best[0] && !licensed.empty())
            ? preferences[positioned]
            : preferences[combined];
  }
  void write(std::ostream &out) const {
    out << bag.total << '\t' << bag.fills.size() << '\t';
    for (Id i = 0; i < licensed.size(); ++i) {
      if (i)
        out << ',';
      out << licensed[i];
    }
    for (auto &choice : preferences) {
      out << '\t' << vocabulary.name(choice.word) << '\t';
      for (Id n : choice.best)
        out << n << ',';
      out << choice.ties;
    }
    out << '\n';
  }
};

int run(int argc, char **argv) {
  require(argc >= 4,
          "Provide requests, response path and teaching projection(s)");
  Memory memory(argv[1]);
  for (int i = 3; i < argc; ++i)
    memory.read(argv[i]);
  size_t placements = 0, spellings = 0;
  for (auto &bag : memory.groups) {
    placements += bag.local.cells.size();
    spellings += bag.fills.size();
  }
  std::cerr << memory.observations << " teaching rows, "
            << memory.requests.size() << " requests, " << memory.groups.size()
            << " remaining multisets, " << spellings << " literal fillings, "
            << placements << " displacements, " << memory.any_bag.cells.size()
            << " unrestricted displacements\n";
  std::ofstream out(argv[2]);
  require(out.good(), "Cannot create choices");
  out << "articles\tfillings\tlicensed";
  for (auto title : titles)
    out << '\t' << title << '\t' << title << "_evidence";
  out << '\n';
  for (auto &q : memory.requests)
    Request(memory, q).write(out);
  out.close();
  require(out.good(), "Cannot write all choices");
  return 0;
}
} // namespace omission

int main(int argc, char **argv) {
  try {
    return omission::run(argc, argv);
  } catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
  }
}
