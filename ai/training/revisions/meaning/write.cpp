// Use old occupants and the four exterior positions. The number of new words,
// the new occupants and the article labels are absent from this interface.
#include "usage.hpp"
#include <tuple>

namespace {
using namespace edits;

struct Query {
  Id x;
  Sides frame;
};
using Grade = std::array<Id, 4>;

struct Ballot {
  Id winner = 0;
  Grade best{};
  void offer(Id y, Grade score) {
    if (score > best) {
      best = score;
      winner = y;
    } else if (score == best)
      winner = 0;
  }
};

enum Method {
  forward,
  both,
  backward,
  weaker,
  popular,
  aligned,
  columns,
  inside,
  plain,
  mirror,
  together,
  ordinary,
  eligible,
  reflected,
  bridge,
  chain,
  strength,
  prevalent,
  joint,
  union_cells,
  swapped,
  retry,
  common,
  ranked,
  near,
  all_plain,
  wrong,
  all_columns,
  forward_first,
  aligned_first,
  bridge_first,
  joint_first,
  swapped_first,
  total
};
constexpr std::array<Text, total> names{
    "forward",       "both",          "backward",     "weaker",
    "popular",       "aligned",       "columns",      "inside",
    "plain",         "mirror",        "together",     "ordinary",
    "eligible",      "reflected",     "bridge",       "chain",
    "strength",      "prevalent",     "joint",        "union_cells",
    "swapped",       "retry",         "common",       "ranked",
    "near",          "all_plain",     "wrong",        "all_columns",
    "forward_first", "aligned_first", "bridge_first", "joint_first",
    "swapped_first"};
using Choices = std::array<Ballot, total>;

struct Agreement {
  Id highest = 0, pages = 0, last = 0;
  void add(Id value, Id page) {
    if (value > highest) {
      highest = value;
      pages = 0;
      last = 0;
    }
    if (value == highest && page != last) {
      ++pages;
      last = page;
    }
  }
  Grade grade(Id n, Id order = 0) const { return {highest, pages, n, order}; }
};

Id sign(Sides a, Sides b) {
  Id mask = 0;
  for (Id i = 0; i < 4; ++i)
    if (a[i] && a[i] == b[i])
      mask |= 1u << i;
  return mask;
}
Id count(Id marks) { return std::popcount(marks); }
Id unordered(Sides a, Sides b) {
  Id n = 0;
  for (Id v : a) {
    if (!v)
      continue;
    for (auto &w : b)
      if (w == v) {
        w = 0;
        ++n;
        break;
      }
  }
  return n;
}

struct Personal {
  Id all = 0, same = 0, adjacent = 0, recognized = 0;
  Agreement full, closer, any, reflected, reciprocal, immediate, anywhere,
      reversed;
  void add(Query q, Edit e) {
    Id match = sign(q.frame, e.sides);
    if (match == 15u)
      same = 1;
    if ((match & 6u) == 6u)
      adjacent = 1;
    reciprocal.add(count(match), e.page);
    recognized |= match;
    Id free = unordered(q.frame, e.sides);
    std::ranges::reverse(e.sides);
    Id mirror_hits = count(sign(q.frame, e.sides));
    immediate.add(count(match & 6u), e.page);
    anywhere.add(free, e.page);
    reversed.add(mirror_hits, e.page);
    if (e.x != q.x)
      return;
    all |= match;
    full.add(count(match), e.page);
    closer.add(count(match & 6u), e.page);
    any.add(free, e.page);
    reflected.add(mirror_hits, e.page);
  }
};
struct General {
  Id best = 0, all = 0, back = 0;
  General(Query q, std::span<const Sample> visits) {
    for (auto s : visits) {
      Id match = sign(q.frame, s.sides);
      all |= match;
      best = std::max(best, count(match));
      std::ranges::reverse(s.sides);
      back = std::max(back, count(sign(q.frame, s.sides)));
    }
  }
};

class Reader {
  Usage usage;
  std::vector<Edit> examples;
  std::vector<Arc> direct;
  std::vector<Pathway> indirect;
  std::vector<Id> offset;
  std::vector<std::vector<Id>> observed, via;

  void earlier(Query q, Id k, Choices &out, Sides &matches) const {
    const auto &a = direct[k];
    Id y = a.other(q.x), n = a.from(q.x), m = a.from(y);
    Personal p;
    for (Id j = offset[k]; j < offset[k + 1]; ++j)
      p.add(q, examples[j]);
    matches[0] += p.same;
    matches[1] += p.adjacent;
    out[both].offer(y, {a.pages});
    out[backward].offer(y, {m});
    out[weaker].offer(y, {std::min({n, m, a.pages / 2})});
    out[together].offer(y, p.reciprocal.grade(a.pages));
    // Keep the same eligible partners and use the first supporting
    // occurrence to resolve ties, before and after the position tests.
    Id earliest = no - std::min(a.first, a.second);
    out[common].offer(y, {a.pages, earliest});
    out[ranked].offer(y, p.reciprocal.grade(a.pages, earliest));
    out[near].offer(y, p.immediate.grade(a.pages, earliest));
    out[all_plain].offer(y, p.anywhere.grade(a.pages, earliest));
    out[wrong].offer(y, p.reversed.grade(a.pages, earliest));
    out[all_columns].offer(y, {count(p.recognized), a.pages, earliest});
    if (!n)
      return;
    Id first = no - (q.x == a.x ? a.first : a.second);
    out[forward_first].offer(y, {n, first});
    out[aligned_first].offer(y, p.full.grade(n, first));
    out[forward].offer(y, {n});
    out[popular].offer(y, {usage.ranges[y].pages});
    out[aligned].offer(y, p.full.grade(n));
    out[columns].offer(y, {count(p.all), n});
    out[inside].offer(y, p.closer.grade(n));
    out[plain].offer(y, p.any.grade(n));
    out[mirror].offer(y, p.reflected.grade(n));
    General g(q, usage.visits(y));
    out[ordinary].offer(y, {g.best, n});
    out[eligible].offer(y, {count(g.all), n});
    out[reflected].offer(y, {g.back, n});
  }

  void later(Query q, Id k, Choices &out) const {
    const auto &a = indirect[k];
    Id y = q.x == a.x ? a.y : a.x;
    Id n = q.x == a.x ? a.chain : a.reverse;
    out[bridge].offer(y, {a.count});
    out[chain].offer(y, {n});
    out[strength].offer(y, {a.best});
    out[prevalent].offer(y, {usage.ranges[y].pages});
    General g(q, usage.visits(y));
    out[joint].offer(y, {g.best, a.count});
    out[union_cells].offer(y, {count(g.all), a.count});
    out[swapped].offer(y, {g.back, a.count});
    out[bridge_first].offer(y, {a.count, no - y});
    out[joint_first].offer(y, {g.best, a.count, no - y});
    out[swapped_first].offer(y, {g.back, a.count, no - y});
  }

public:
  explicit Reader(Path folder)
      : usage(folder), examples(read<Edit>(folder / "edits")),
        direct(read<Arc>(folder / "arcs")),
        indirect(read<Pathway>(folder / "pathways")),
        observed(usage.ranges.size() - 1), via(observed.size()) {
    std::ranges::sort(examples, {}, [](const Edit &a) {
      return std::tuple(a.pair(), a.page, a.line);
    });
    Id start = 0;
    for (Id i = 0; i < direct.size(); ++i) {
      const auto &a = direct[i];
      offset.push_back(start);
      for (Id j = 0; j < a.changes; ++j) {
        auto e = examples.at(start++);
        if (e.pair() != std::pair(a.x, a.y))
          throw std::runtime_error("Mismatched observation");
      }
      observed.at(a.x).push_back(i);
      observed.at(a.y).push_back(i);
    }
    offset.push_back(start);
    check(start == examples.size(), "Extra observations");
    for (Id i = 0; i < indirect.size(); ++i) {
      via.at(indirect[i].x).push_back(i);
      via.at(indirect[i].y).push_back(i);
    }
  }

  void ask(Query q) const {
    Choices out{};
    Sides matches{};
    for (auto i : observed.at(q.x))
      earlier(q, i, out, matches);
    for (auto i : via.at(q.x))
      later(q, i, out);
    // Resolve a missing or tied aligned decision only if the substitute
    // draws on at least two distinct intermediaries.
    out[retry] = out[aligned];
    if (!out[retry].winner && out[joint].best[1] >= 2)
      out[retry] = out[joint];
    std::cout << q.x << ' ' << matches[0] << ' ' << matches[1] << ' '
              << observed[q.x].size() << ' ' << via[q.x].size();
    for (const auto &a : out)
      std::cout << ' ' << a.winner;
    std::cout << '\n';
  }
};
} // namespace
int main(int argc, char **argv) try {
  check(argc == 2, "Supply training folder");
  Reader writer(argv[1]);
  std::cout << "x same adjacent observed via";
  for (auto method : names)
    std::cout << ' ' << method;
  std::cout << '\n';
  Query q;
  while (std::cin >> q.x) {
    for (auto &word : q.frame)
      if (!(std::cin >> word))
        throw std::runtime_error("Missing exterior token");
    writer.ask(q);
  }
  check(std::cin.eof(), "Invalid request");
  std::cout.flush();
  check(bool(std::cout), "Write failed");
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
