// Sensitivity to the precedence of the training sites.  Rebuild both
// orders through the parent writer's nomination and ballot functions.
#include "../vote.hpp"
#include <iostream>

namespace precedence {
using namespace returns;
enum Rule { literal, position, mass, written, offset, identity, ways };
struct Choice {
  Id origin, support, flags;
  Reply words;
  bool operator==(const Choice &) const = default;
};
struct Panel {
  std::array<Choice, ways> winners;
  Reply late;
  bool operator==(const Panel &) const = default;
};
struct Record {
  Id number;
  Panel whole, columns;
  bool operator==(const Record &) const = default;
};
static_assert(sizeof(Record) == 484);

struct Candidate {
  Ballot move;
  Reply raw, actual;

  Reply key(Id way) const {
    auto a = move.pair;
    if (way == literal)
      return raw;
    if (way == position)
      return move.key;
    auto result = actual;
    if (way == written || (a.unchanged() && way != identity))
      return result;
    for (Id j = 0; j < a.w && j + a.h < horizon; ++j) {
      Id k = way == identity ? j + a.x : way == mass ? actual[j + a.h] : j;
      result[j + a.h] = label + k;
    }
    return result;
  }

  bool marks(Id way) const {
    return way != literal &&
           (way == identity ? move.pair.w != 0 : move.moves());
  }
};

struct Election {
  std::vector<Candidate> votes;
  std::vector<Reply> keys;

  void add(Span train, Span prefix, Id i, Id p, Pairs options) {
    Reply raw = after(train, p);
    Ballot b{{i, p, 0, 0, 0, 0, 0, 0, horizon, 0}, raw, false};
    if (!options.empty())
      b = nomination(train, options, Filter::joined).ballot;
    votes.push_back({b, raw, spell(b.key, prefix)});
  }

  void fill(Panel &result, Id way, Voice voice) const {
    auto t = count(keys, voice);
    const auto &first = votes[t.first];
    const auto &a = first.move.pair;
    const auto &answer = way == literal ? first.raw : first.actual;
    Id support = 0, marked = 0;
    bool mixed = false;
    for (Id j = 0; j < keys.size(); ++j) {
      if (keys[j] != keys[t.first])
        continue;
      ++support;
      marked += votes[j].marks(way);
      mixed |= way != literal && votes[j].actual != answer;
    }
    if (support != t.n)
      throw std::runtime_error("Changed group size");
    Id flags = first.marks(way) + 2 * (marked > 0) + 4 * t.tied +
               8 * a.unchanged() + 16 * (a.w + a.h > horizon) +
               32 * (first.actual != first.raw) + 64 * mixed +
               128 * (marked == support) + 256 * first.move.ambiguous;
    result.winners[way] = {a.p, support, flags, answer};
    if (way == literal)
      result.late = first.actual;
  }

  Record tally(Id i) {
    Record result{};
    result.number = i;
    for (Id way = 0; way < ways; ++way) {
      keys.clear();
      for (const auto &d : votes)
        keys.push_back(d.key(way));
      fill(result.whole, way, Voice::whole);
      fill(result.columns, way, Voice::column);
    }
    return result;
  }
};

void run(Source s, const Path &previous, const Path &destination) {
  File<Literal> literal(s.table("literal", "one"));
  File<Id> sites(s.table("literal", "one.witnesses"));
  File<Pair> pairs(name(s, "one", "pairs"));
  File<Record> forward(previous);
  Text train(s.index()), target(s.target());
  Binary output(destination);
  Election election;
  size_t first = 0, at = 0, record = 0, visits = 0;
  Id row = 0;
  for (Id i = 0; i < target.tokens(); ++i) {
    auto n = literal[i].count();
    auto j = first;
    first += n;
    if (at == pairs.size() || pairs[at].number != i)
      continue;
    while (target.starts[row + 1] - row - 3 <= i)
      ++row;
    Span prefix = target.row(row).first(i + row + 3 - target.starts[row]);
    election.votes.clear();
    visits += n;
    for (; j < first; ++j) {
      Id p = sites[j];
      auto begin = at;
      while (at < pairs.size() && pairs[at].number == i && pairs[at].p == p)
        ++at;
      election.add(train.words.view(), prefix, i, p,
                   pairs.view().subspan(begin, at - begin));
    }
    if (forward[record] != election.tally(i))
      throw std::runtime_error("Forward replication failed at " +
                               std::to_string(i));
    std::ranges::reverse(election.votes);
    output.add(election.tally(i));
    ++record;
  }
  output.close();
  require(at == pairs.size() && record == forward.size() &&
              first == sites.size(),
          "Unconsumed vote records");
  std::cout << record << " ballots in each order, " << visits
            << " sites, forward fields confirmed\n";
}
} // namespace precedence
int main(int argc, char **argv) try {
  prose::require(argc == 5, "Expected base split forward reversed");
  precedence::run({argv[1], argv[2]}, argv[3], argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
