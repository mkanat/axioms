// Preserve the addresses behind every chosen reply. Positions within X have
// private symbols that cannot occur as spellings in either partition.
#pragma once
#include "positions.hpp"
#include <optional>

namespace opening {
constexpr Id mark = 1u << 30;
inline Reply proposal(const Training &t, Site y, Id w) {
  Span row = t.rows.row(y.row);
  Reply reply{};
  for (Id j = 0; j < horizon; ++j) {
    if (w && y.step <= j && j < y.step + w) {
      reply[j] = mark + j - y.step;
      continue;
    }
    Id absolute = y.cut + j;
    if (w && j >= y.step + w)
      absolute = absolute - w + y.w;
    if (absolute >= row.size())
      break;
    reply[j] = row[absolute];
  }
  return reply;
}
inline Reply surface(Reply reply, Span visible, Id shift = 0) {
  for (Id &v : reply)
    if (v >= mark) {
      Id i = v - mark + shift;
      if (i >= visible.size())
        throw std::runtime_error("Invalid return position");
      v = visible[i];
    }
  return reply;
}
struct Choice {
  Id count = 0, tie = 0, first = missing;
};
struct Pair {
  Choice whole, column;
};
struct Stats {
  Id n = 0, pages = 0, repeats = 0;
};
struct Result {
  Query x;
  Stats original;
  Choice earlier;
  Id exact = 0, L = 0, first = missing;
  Stats retained;
  Pair literal, moving;
};
static_assert(sizeof(Result) == 120);

inline std::pair<bool, Id> fit(Span p, Span d, Id b, Id c) {
  Id n = std::min(p.size(), d.size());
  while (b + c < n && p[b] == d[b])
    ++b;
  while (b + c < n && p[p.size() - 1 - c] == d[d.size() - 1 - c])
    ++c;
  return {p.size() == d.size() && b + c == n, b + c};
}
struct Hash {
  size_t operator()(const Reply &a) const {
    size_t h = 7;
    for (Id v : a)
      h = h * 1000003 + v;
    return h;
  }
};
template <class Table> Choice winner(const Table &table) {
  Choice best;
  for (const auto &[key, x] : table) {
    if (x.count > best.count)
      best = x;
    else if (x.count == best.count) {
      best.first = std::min(best.first, x.first);
      best.tie = 1;
    }
  }
  return best;
}
inline Pair count(const Evidence &s, Span included, Id w, bool columns) {
  if (included.size() == 1)
    return {{1, 0, included.front()}, {1, 0, included.front()}};
  std::unordered_map<Reply, Choice, Hash> votes;
  for (Id p : included) {
    auto &v = votes[proposal(s.train, s.records[p], w)];
    if (!v.count++)
      v.first = p;
  }
  Choice whole = winner(votes);
  if (!columns)
    return {whole, {}};
  std::vector<decltype(votes)::const_iterator> alive;
  for (auto i = votes.cbegin(); i != votes.cend(); ++i)
    alive.push_back(i);
  Id tied = 0;
  for (Id j = 0; j < horizon && alive.size() > 1; ++j) {
    std::unordered_map<Id, Choice> by_position;
    for (auto i : alive) {
      Choice &v = by_position[i->first[j]];
      v.count += i->second.count;
      v.first = std::min(v.first, i->second.first);
    }
    auto selected = winner(by_position);
    tied |= selected.tie;
    Id word = proposal(s.train, s.records[selected.first], w)[j];
    std::erase_if(alive, [=](auto i) { return i->first[j] != word; });
  }
  if (alive.size() != 1)
    throw std::runtime_error("Ambiguous final choice");
  auto surviving = alive.front()->second;
  surviving.tie = tied;
  return {whole, surviving};
}
inline Stats stats(const Study &s, Span members) {
  Stats total{Id(members.size())};
  Id prev = missing;
  for (Id p : members) {
    auto site = s.records[p];
    auto page = s.train.pages[site.row];
    total.pages += page != prev;
    total.repeats += site.step < horizon;
    prev = page;
  }
  return total;
}
} // namespace opening
