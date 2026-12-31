#pragma once
#include "../vote.hpp"

namespace direction {
using namespace descriptions;
struct Cursor {
  Id left = 0, right = 0;
  Id position() const { return left + right; }
  Id ask(const Support &s, bool reverse) const {
    auto n = s.text->size();
    require(n >= position(), "Passed a boundary");
    if (n == position())
      return 0;
    return (*s.text)[reverse ? n - 1 - right : left];
  }
  void advance(bool reverse) {
    if (reverse)
      ++right;
    else
      ++left;
  }
};

template <class F> Id election(const Pool &pool, F f, Id size = missing) {
  Id best = 0;
  Id chosen = missing;
  std::map<Id, Id> votes;
  for (auto &s : pool)
    if (size == missing || s.text->size() == size)
      ++votes[f(s)];
  for (auto &s : pool) {
    if (size != missing && s.text->size() != size)
      continue;
    auto answer = f(s);
    Id count = votes.at(answer);
    if (count > best) {
      chosen = answer;
      best = count;
    }
  }
  require(chosen != missing, "No election");
  return chosen;
}
inline Id length(const Pool &pool) {
  return election(pool, [](auto &s) { return Id(s.text->size()); });
}
inline Pool fixed(Pool pool) {
  Id n = length(pool);
  std::erase_if(pool, [n](auto &s) { return s.text->size() != n; });
  return pool;
}

struct Order {
  bool right_first, switch_edges;
  const char *label;
  bool next(const Cursor &p) const {
    return right_first != (switch_edges && p.position() % 2);
  }
};

constexpr std::array orders{
    Order{false, false, "left"}, Order{true, false, "right"},
    Order{false, true, "left_right"}, Order{true, true, "right_left"}};

struct Result {
  Written answer;
  Id revised = 0;
};

// A fixed-length comparison is simply this procedure on fixed(pool).
inline Result serial(Pool pool, Order order, bool replan = false) {
  Cursor cursor;
  Id estimated = missing, changes = 0;
  while (true) {
    if (replan) {
      Id n = length(pool);
      changes += estimated != missing && n != estimated;
      estimated = n;
    }
    if (pool.size() == 1)
      break;
    bool reverse = order.next(cursor);
    auto ask = [&](auto &s) { return cursor.ask(s, reverse); };
    Id w = election(pool, ask, estimated);
    std::erase_if(pool, [&](auto &s) { return ask(s) != w; });
    require(!pool.empty(), "Lost agreement");
    if (!w)
      break;
    cursor.advance(reverse);
  }
  return {pool.front().finish(), changes};
}

// Rows agreeing at just the adjacent position from this origin re-enter.
// The spelling is returned in ordinary reading order.
inline Written reenter(const Pool &pool, bool reverse) {
  Seq out;
  Cursor cursor;
  Id page = missing;
  for (;;) {
    Pool agree;
    Id n = cursor.position();
    for (auto &s : pool) {
      size_t k = s.text->size();
      if (k >= n && (!n || (*s.text)[reverse ? k - n : n - 1] == out.back()))
        agree.push_back(s);
    }
    auto ask = [&](auto &s) { return cursor.ask(s, reverse); };
    Id w = election(agree, ask);
    page = std::ranges::find(agree, w, ask)->p->s.page;
    if (!w || out.size() == limit) {
      if (reverse)
        std::ranges::reverse(out);
      return {out, page, w ? State::Limit : State::End};
    }
    out.push_back(w);
    cursor.advance(reverse);
  }
}

inline Id novel(const Pool &pool, const Written &w) {
  return w.state == State::End && std::ranges::none_of(pool, [&](auto &s) {
           return *s.text == w.words;
         });
}
} // namespace direction
