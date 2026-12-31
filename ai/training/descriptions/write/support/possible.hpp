#pragma once
#include "../breadth/choose.hpp"

namespace support {
using namespace descriptions;

// Independent witnesses for each target column. The flags include the
// terminating End at index n. "from_end" runs from End toward Start.
enum Flag : Id {
  any = 1,
  from_start = 2,
  from_end = 4,
  joint = 8,
  pair = 16,
  triple = 32,
  joined = 64,
  all = 127
};

struct Possible {
  Span target;
  Seq columns;
  Id exact = 0;
  explicit Possible(Span goal) : target(goal), columns(goal.size() + 1) {}
  void inspect(Span proposed) {
    exact += same(target, proposed);
    auto n = target.size();
    auto m = proposed.size();
    auto equal_length = n == m;
    if (equal_length)
      columns[n] |= from_end;
    columns[n] |= any;
    for (size_t i = 0; i <= n; ++i) {
      auto &flags = columns[i];
      if (i < n && !(flags & any) &&
          std::ranges::find(proposed, target[i]) != proposed.end())
        flags |= any;
      if (i < std::min(n, m) && proposed[m - i - 1] == target[n - i - 1])
        flags |= from_end;
      if (i > m || word(proposed, i) != word(target, i))
        continue;
      flags |= from_start;
      if (equal_length)
        flags |= joint;
      if (i && proposed[i - 1] != target[i - 1])
        continue;
      flags |= pair;
      if (equal_length)
        flags |= joined;
      if (i < 2 || proposed[i - 2] == target[i - 2])
        flags |= triple;
    }
  }
  Id result() const {
    Id flags = all;
    for (Id column : columns)
      flags &= column;
    return flags;
  }
};

struct Summary {
  Id pages, first = 0, n = 0, novel = 0;
  Possible reach;
  Written vote, parallel, reopen;
  explicit Summary(Span target, const Pool &p, const Written &fallback)
      : pages(p.size()), reach(target), vote(fallback), parallel(fallback),
        reopen(fallback) {
    if (p.empty())
      return;
    vote = whole(p).finish();
    parallel = breadth::parallel(p, fallback);
    reopen = descriptions::reopen(p, {}, fallback);
    bool p_seen = false, r_seen = false;
    for (auto &s : p) {
      first |= s.text->front() == target.front();
      n += *s.text == vote.words;
      p_seen |= *s.text == parallel.words;
      r_seen |= *s.text == reopen.words;
      reach.inspect(*s.text);
    }
    novel = Id(!p_seen) + 2 * Id(!r_seen && reopen.state == State::End);
    require((reach.result() & joint) || !hit(parallel), "Unsupported joint");
    require((reach.result() & pair) || !hit(reopen), "Unsupported chain");
    require(reach.exact || !hit(vote), "Unsupported whole");
    require(!reach.exact || reach.result() == all, "Unreachable observed row");
  }
  Id hit(const Written &w) const {
    return w.state == State::End && same(reach.target, w.words);
  }
  Seq report() const {
    return {pages,     first,         reach.result(), reach.exact, n,
            hit(vote), hit(parallel), hit(reopen),    novel};
  }
};
} // namespace support
