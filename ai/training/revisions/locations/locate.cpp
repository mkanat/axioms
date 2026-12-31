// One paragraph pair per request, with hidden sites identified by zero.
// Spellings have only local equality. The writer has no answer strings.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

namespace {
constexpr int off = -1;
using Row = std::vector<int>;
using Edge = std::pair<int, int>;
using Edges = std::vector<Edge>;
enum class Rule { mutual, forward, blind, sides, late };
void require(bool ok) {
  if (!ok)
    throw std::runtime_error("Invalid row or assignment");
}
int size(const Row &r) { return static_cast<int>(r.size()); }
bool inside(const Row &r, int i) { return i >= 0 && i < size(r); }

struct Neighbors {
  Row left, right;
  bool late;
  explicit Neighbors(const Row &pairs, bool late = false)
      : left(pairs.size()), right(pairs.size()), late(late) {
    int p = off;
    for (int i = 0; i < size(pairs); ++i) {
      left[i] = p;
      if (pairs[i] != off)
        p = i;
    }
    p = off;
    for (int i = size(pairs); i-- > 0;) {
      right[i] = p;
      if (pairs[i] != off)
        p = i;
    }
  }
  int nearest(int i) const {
    int l = left[i], r = right[i];
    if (r < 0)
      return l;
    if (l < 0)
      return r;
    return i - l < r - i || (i - l == r - i && !late) ? l : r;
  }
  std::array<int, 2> options(int i, bool both) const {
    if (both)
      return {left[i], right[i]};
    return {nearest(i), off};
  }
};

struct Alignment {
  Row old, fresh;
  Alignment(const Row &x, const Row &y, const Edges &initial)
      : old(x.size(), off), fresh(y.size(), off) {
    for (auto [a, b] : initial) {
      require(inside(x, a) && inside(y, b) && x[a] && x[a] == y[b]);
      admit(a, b);
    }
  }
  void admit(int p, int q) {
    require(inside(old, p) && inside(fresh, q) && old[p] < 0 && fresh[q] < 0);
    old[p] = q;
    fresh[q] = p;
  }
  bool returns(int p, int q, const Neighbors &back, bool both) const {
    for (int b : back.options(q, both))
      if (b >= 0 && fresh[b] + q - b == p)
        return true;
    return false;
  }
  Edges round(const Row &x, const Row &y, Rule rule) const {
    bool both = rule == Rule::sides, late = rule == Rule::late;
    Neighbors front(old, late), back(fresh, late);
    Edges votes;
    for (int p = 0; p < size(x); ++p) {
      if (!x[p] || old[p] != off)
        continue;
      int previous = off;
      for (int a : front.options(p, both)) {
        if (a < 0)
          continue;
        int q = old[a] + p - a;
        if (!inside(y, q) || q == previous || !y[q] || fresh[q] != off)
          continue;
        previous = q;
        if (rule != Rule::blind && y[q] != x[p])
          continue;
        if (rule == Rule::forward || returns(p, q, back, both))
          votes.emplace_back(p, q);
      }
    }
    if (both) {
      Row from(x.size(), 0), to(y.size(), 0);
      for (auto [p, q] : votes) {
        ++from[p];
        ++to[q];
      }
      std::erase_if(votes, [&](Edge edge) {
        return from[edge.first] != 1 || to[edge.second] != 1;
      });
    } else if (rule == Rule::forward) {
      Row winner(y.size(), off);
      auto key = [&](int p) { return Edge{std::abs(p - front.nearest(p)), p}; };
      for (auto [p, q] : votes)
        if (winner[q] < 0 || key(p) < key(winner[q]))
          winner[q] = p;
      std::erase_if(
          votes, [&](Edge edge) { return winner[edge.second] != edge.first; });
    }
    return votes;
  }
};

struct Growth {
  int steps = 0;
  std::array<int, 3> added{};
  Row first, second, last;
  Growth(const Row &x, const Row &y, Alignment state, Rule rule,
         bool reverse = false) {
    for (;;) {
      if (steps == 1)
        first = state.old;
      if (steps == 2)
        second = state.old;
      auto votes = state.round(x, y, rule);
      if (votes.empty())
        break;
      for (auto [p, q] : votes)
        state.admit(p, q);
      added[std::min(steps, 2)] += static_cast<int>(votes.size());
      ++steps;
    }
    last = reverse ? state.fresh : state.old;
    if (steps < 1)
      first = last;
    if (steps < 2)
      second = last;
  }
};

Row rotate(const Row &y, const Row &initial) {
  Row out = y;
  int previous = off, first = off;
  for (int i = 0; i < size(y); ++i) {
    if (!y[i] || initial[i] >= 0)
      continue;
    if (previous < 0)
      first = i;
    else
      out[i] = y[previous];
    previous = i;
  }
  if (first >= 0)
    out[first] = y[previous];
  return out;
}

Row ordinal(const Row &x, const Row &y) {
  // Keep order only for spellings with identical counts on the two sides.
  int n = size(x) + size(y) + 1;
  std::vector<Row> slots(n);
  Row amount(n), seen(n);
  for (int w : x)
    ++amount[w];
  for (int i = 0; i < size(y); ++i)
    slots[y[i]].push_back(i);
  Row map(x.size(), off);
  for (int i = 0; i < size(x); ++i) {
    int w = x[i];
    if (w && amount[w] == size(slots[w]))
      map[i] = slots[w][seen[w]++];
  }
  return map;
}

void append(std::vector<Row> &out, const Row &map, const Row &queries,
            bool late = false) {
  Neighbors n(map, late);
  for (int k = 0; k < size(queries); ++k) {
    int p = queries[k], i = n.nearest(p), l = n.left[p], r = n.right[p];
    out[k].push_back(i < 0 ? off : map[i] + p - i);
    bool agree = l >= 0 && r >= 0 && map[l] - l == map[r] - r;
    out[k].push_back(agree ? p + map[l] - l : off);
  }
}

struct Request {
  int earlier, later, strict;
  Row x, y, queries;
  Edges seed, triples;

  bool read(std::istream &in) {
    in >> std::ws;
    if (in.eof())
      return false;
    int m, n, k, s, t;
    require(bool(in >> earlier >> later >> strict >> m >> n >> k >> s >> t));
    require(earlier >= 0 && later >= off && (strict == 1 || strict == 0) &&
            m > 0 && n >= 0 && m < 10000000 && n < 10000000 && k > 0 &&
            k <= m && s >= 0 && s <= m && t >= 0 && t <= m &&
            (n == 0) == (later == off));
    auto words = [&](Row &v, int count) {
      v.resize(count);
      for (auto &w : v)
        require(bool(in >> w) && w >= 0 && w <= m + n);
    };
    auto pairs = [&](Edges &v, int count) {
      v.resize(count);
      for (auto &[a, b] : v)
        require(bool(in >> a >> b));
    };
    words(x, m);
    words(y, n);
    words(queries, k);
    for (int p : queries)
      require(inside(x, p) && !x[p]);
    pairs(seed, s);
    pairs(triples, t);
    return true;
  }

  void write(std::ostream &out) const {
    Alignment initial(x, y, seed);
    auto back = initial;
    std::swap(back.old, back.fresh);
    Growth main(x, y, initial, Rule::mutual);
    std::vector<Row> answers(queries.size());
    for (int k = 0; k < size(queries); ++k) {
      int p = queries[k];
      answers[k] = {p, p + size(y) - size(x)};
    }
    append(answers, Alignment(x, y, triples).old, queries);
    append(answers, ordinal(x, y), queries);
    append(answers, initial.old, queries);
    append(answers, main.first, queries);
    append(answers, main.second, queries);
    append(answers, main.last, queries);
    append(answers, Growth(x, y, initial, Rule::forward).last, queries);
    append(answers, Growth(y, x, back, Rule::forward, true).last, queries);
    append(answers, Growth(x, y, initial, Rule::blind).last, queries);
    append(answers,
           Growth(x, rotate(y, initial.fresh), initial, Rule::mutual).last,
           queries);
    append(answers, Growth(x, y, initial, Rule::sides).last, queries);
    append(answers, initial.old, queries, true);
    append(answers, Growth(x, y, initial, Rule::late).last, queries, true);
    for (int k = 0; k < size(queries); ++k) {
      out << earlier << '\t' << queries[k] << '\t' << later << '\t' << strict
          << '\t' << seed.size() << '\t' << main.steps;
      for (int count : main.added)
        out << '\t' << count;
      for (int q : answers[k])
        out << '\t' << (inside(y, q) ? q : off);
      out << '\n';
    }
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 3);
  std::ifstream in(argv[1]);
  std::ofstream out(argv[2]);
  require(bool(in) && bool(out));
  out.exceptions(std::ios::badbit | std::ios::failbit);
  Request query;
  while (query.read(in))
    query.write(out);
  require(in.eof() && !in.bad());
  out.close();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
