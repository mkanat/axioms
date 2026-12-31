#pragma once
#include "vote.hpp"
#include <iostream>

enum class Method { Reopen, First, Once };
struct Move {
  At origin;
  Vote answer;
  int seen;
  bool changed;
};

struct Result {
  Text continuation;
  int cuts = 0;
  int changes = 0;
  int consumed = 0;
  int first = -1;
  std::vector<Move> taken;
};

inline Vote fallback(Id token) {
  Vote v;
  v.proposal.words = {token};
  return v;
}

inline int room(Line x, int cap) { return std::min(int(x.size()), cap); }

inline void continue_left(Result &result, Line a, int x, int cap) {
  auto rest = a.subspan(x);
  int n = room(rest, cap - int(result.continuation.size()));
  result.continuation.insert(result.continuation.end(), rest.begin(),
                             rest.begin() + n);
}

// Nothing in a request reveals where the right-hand text will end.
inline Result write(Line a, Line prefix, At p, const PositionTable &positions,
                    int cap, Choice rule, Method method, bool trace,
                    const PositionTable *old = nullptr) {
  if (a.empty() || a.back() != END || p.y > int(prefix.size()) || p.x < 0 ||
      p.x >= int(a.size()) || p.y < 0 || cap < 1)
    throw std::runtime_error("Invalid writing request");
  Result result;
  Text b = copy_part(prefix);
  const int k = int(prefix.size());
  int x = p.x, y = p.y;
  // Walk until the supplied part is covered. If the final covered pair
  // straddles the cut, only its unsupplied positions may be written.
  while (x < int(a.size()) && int(result.continuation.size()) < cap) {
    const int visible = k - std::min(y, k);
    const auto &now = old && result.cuts ? *old : positions;
    Vote picked = now.decide(a, b, {x, y}, rule);
    if (!picked.valid()) {
      if (visible) {
        ++y;
        x += a[x] != END;
        continue;
      }
      picked = fallback(a[x]);
    }
    auto &offer = picked.proposal;
    const int height = int(offer.words.size());
    if (height <= visible) {
      y += height;
      x += offer.take;
      continue;
    }
    if (!result.cuts)
      result.first = x;
    bool changed = !std::ranges::equal(a.subspan(x, offer.take), offer.words);
    if (trace)
      result.taken.push_back({{x, y}, picked, visible, changed});
    int n = std::min(height - visible, cap - int(result.continuation.size()));
    auto start = offer.words.begin() + visible;
    result.continuation.insert(result.continuation.end(), start, start + n);
    b.insert(b.end(), start, start + n);
    ++result.cuts;
    result.changes += changed;
    result.consumed += offer.take;
    y += height;
    x += offer.take;
    if (method == Method::First || (method == Method::Once && changed)) {
      continue_left(result, a, x, cap);
      break;
    }
  }
  if (result.continuation.empty())
    throw std::runtime_error("No words or End written");
  return result;
}
