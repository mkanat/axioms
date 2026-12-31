// Enumerate all distinct orders. Hold fixed the collection observations while
// varying the evidence used to prefer a direction for pairs of positions.
#pragma once
#include "tables.hpp"
#include <compare>
#include <numeric>
#include <optional>

namespace orders {
enum Method {
  short_row,
  joint,
  opposite,
  unsigned_pair,
  sign_pair,
  present,
  source,
  direct,
  early,
  literal,
  methods
};
constexpr std::array<View, methods> names{
    "short",   "joint",  "mirror", "unsigned", "sign",
    "present", "source", "direct", "early",    "literal"};

inline int prefer(const Votes &votes, Pattern p, Method rule) {
  auto &v = votes.balance;
  auto all = std::accumulate(v.begin(), v.end(), 0);
  int count = v[p];
  switch (rule) {
  case short_row:
    return all;
  case opposite:
    count = v[reflected(p)];
    break;
  case unsigned_pair:
    if (direction(p))
      count += v[reflected(p)];
    break;
  case sign_pair:
    if (direction(p) > 0)
      count = v[ab] + v[a_b];
    if (direction(p) < 0)
      count = v[ba] + v[b_a];
    break;
  case present:
    if (direction(p) || p == mixed)
      count = v[ab] + v[a_b] + v[ba] + v[b_a] + v[mixed];
    break;
  case source:
    return direction(p);
  case joint:
  case early:
    break;
  case direct:
  case literal:
    return 0;
  default:
    throw std::logic_error("Unknown direction rule");
  }
  return count ? count : all;
}

struct Score {
  std::array<Id, 4> priority{};
  std::array<Id, maximum> triples{};
  std::array<Id, maximum + 1> pairs{};
  auto operator<=>(const Score &) const = default;
};

struct Winners {
  Score best{};
  std::vector<Id> ranks;
  void consider(const Score &score, Id rank) {
    if (ranks.empty() || score > best) {
      best = score;
      ranks.clear();
    }
    if (score == best)
      ranks.push_back(rank);
  }
};

struct Response {
  Id choices = 0;
  std::vector<Id> observed;
  std::array<Winners, methods> winners;
};

template <class T> using List = std::array<T, maximum + 2>;
using VotesByMethod = std::array<Id, methods>;
using Rivals = std::array<Order, 2>;
struct Reader {
  // Index zero means Start, 1..k distinct local words, and last means End.
  static constexpr Id last = maximum + 1;
  Id n;
  const Tables &training;
  List<Id> code{};
  Order permutation{};
  List<List<Id>> pairs{};
  List<List<List<Id>>> triples{};
  List<List<VotesByMethod>> supports{};

  Reader(const Tables &t, const Row &row) : n(row.tokens.size()), training(t) {
    Id distinct = 0;
    code[0] = start;
    code[last] = end;
    List<Edges> positions{};
    for (Id i = 0; i < n; ++i) {
      if (row.tokens[i] != code[distinct]) {
        code[++distinct] = row.tokens[i];
        positions[distinct] = row.positions[i];
      }
      permutation[i] = distinct;
    }
    for (Id a = 0; a <= distinct; ++a) {
      for (Id b = 1; b <= last; ++b) {
        if (!code[b])
          continue;
        pairs[a][b] = t.count(code[a], code[b]);
        if (b == last)
          continue;
        for (Id c = 1; c <= last; ++c)
          if (code[c])
            triples[a][b][c] = t.count(code[a], code[b], code[c]);
        if (!a || a >= b)
          continue;
        auto p = pattern(positions[a], positions[b]);
        const auto &votes = t.signs.at(key(code[a], code[b]));
        for (Id i = 0; i < methods; ++i) {
          int sign = prefer(votes, p, Method(i));
          supports[a][b][i] = sign > 0;
          supports[b][a][i] = sign < 0;
        }
      }
    }
  }

  void weigh(Response &result, Id count, Id rank) const {
    Score s;
    Id past = 0, previous = 0;
    Id hits3 = 0, hits2 = 0;
    VotesByMethod directions{};
    for (Id i = 0; i <= n; ++i) {
      Id current = i == n ? last : permutation[i];
      s.pairs[i] = pairs[previous][current];
      hits2 += s.pairs[i] > 0;
      if (i) {
        s.triples[i - 1] = triples[past][previous][current];
        hits3 += s.triples[i - 1] > 0;
      }
      if (i < n)
        for (Id j = 0; j < i; ++j) {
          auto &support = supports[permutation[j]][current];
          for (Id m = 0; m < methods; ++m)
            directions[m] += support[m];
        }
      past = previous;
      previous = current;
    }
    // Fixed leading zeros after sorting have no effect within a bag.
    std::ranges::sort(s.triples);
    std::ranges::sort(s.pairs);
    for (Id i = 0; i < methods; ++i) {
      if (i == literal)
        s.priority = {count, hits3, hits2, 0};
      else if (i == early)
        s.priority = {directions[i], hits3, hits2, count};
      else
        s.priority = {hits3, hits2, directions[i], count};
      result.winners[i].consider(s, rank);
    }
  }

  Response write(const std::optional<Rivals> &options) {
    Response result;
    Id compared = 0;
    do {
      Order actual{};
      for (Id i = 0; i < n; ++i)
        actual[i] = code[permutation[i]];
      auto it = training.whole.find(actual);
      Id count = it == training.whole.end() ? 0 : it->second;
      if (count)
        result.observed.push_back(result.choices);
      if (!options || (compared < 2 && actual == options->at(compared))) {
        weigh(result, count, result.choices);
        ++compared;
      }
      ++result.choices;
    } while (
        std::next_permutation(permutation.begin(), permutation.begin() + n));
    require(!options || compared == 2,
            "Rivals failed to match two distinct orders");
    return result;
  }
};
} // namespace orders
