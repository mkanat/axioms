// Several occurrences of the same changed Mass. Inspect a complete list
// for one unchanged Collection. Include every real alternative at the
// tied-origin width for a direct control with independent changes.
#pragma once
#include "../gap/match.hpp"

namespace linked_positions {
using namespace prose;
enum Kind { bound, any, different, controls };

struct Alignment {
  Id nearest = 0, minimum = 0, visits = 0;
  Id length = 0, repeats = 0;
  Id pages = 0, varied = 0;
  std::array<gap::Decision, controls> candidates{};
};

struct Record {
  Id number, extra, groups, x;
  Literal literal;
  gap::Decision final;
  Alignment aligned;
};
static_assert(sizeof(Record) == 43 * sizeof(Id));

struct Plan {
  Id nearest = 0, minimum = 0;
  gap::Interval anchor{};
};

// Count positions reconstructible from literally equal Masses only.
// The repeated positions themselves do not contribute to this minimum.
inline Plan project(const gap::Access &index, Span prompt, Id width) {
  Id x = prompt.back();
  Id fixed = 0, run = 0, n = prompt.size();
  Plan plan;
  gap::Interval best;
  for (Id i = 2; i <= std::min(n, gap::longest); ++i) {
    if (prompt[n - i] == x) {
      if (!plan.nearest)
        plan.nearest = i;
      run = 0;
    } else {
      ++fixed;
      Id span = std::min(++run, gap::depth);
      Id d = i - span + 1;
      auto posts = index.ending(prompt.first(n + 1 - d))[span];
      best.consider(d, span, posts);
    }
    if (plan.nearest && fixed >= 2 && fixed > width &&
        best.positions.size() <= gap::capacity) {
      plan.minimum = i;
      plan.anchor = best;
      break;
    }
  }
  return plan;
}
struct Lengths {
  Id p;
  Id linked = 0, free = 0;
};

class Search {
  Span text;
  gap::Access index;
  gap::Voter voter;
  std::vector<Lengths> sites;
  std::array<gap::Election, controls> choices;

  Lengths inspect(Span prompt, Id p, Id x) const {
    Lengths out{p};
    Id y = text[p];
    if (!y || y == x)
      return out;
    bool same = true;
    for (Id d = 0; d < prompt.size() && text[p - d]; ++d) {
      Id a = prompt[prompt.size() - 1 - d], b = text[p - d];
      if (a == x) {
        if (b == x)
          break;
        same &= b == y;
      } else if (a != b || b == y)
        break;
      out.free = d + 1;
      if (same)
        out.linked = out.free;
    }
    return out;
  }

public:
  Search(Span data, Span offsets, Span postings)
      : text(data), index(text, offsets, postings) {}

  template <class Page> Alignment count(Span prompt, Id w, const Page &page) {
    auto work = project(index, prompt, w);
    Alignment result{};
    result.nearest = work.nearest;
    result.minimum = work.minimum;
    if (!work.minimum)
      return result;
    Id x = prompt.back();
    sites.clear();
    result.visits = work.anchor.positions.size();
    for (Id origin : work.anchor.positions) {
      if (uint64_t(origin) + work.anchor.offset >= text.size())
        continue;
      auto extent = inspect(prompt, origin + work.anchor.offset - 1, x);
      if (extent.free < work.minimum)
        continue;
      sites.push_back(extent);
      result.length = std::max(result.length, extent.linked);
    }
    if (result.length < work.minimum) {
      result.length = 0;
      return result;
    }
    result.repeats = std::ranges::count(prompt.last(result.length), x);
    for (auto &c : choices)
      c.clear();
    Id initial = missing, article = missing;
    bool new_page = false, new_y = false;
    for (auto site : sites) {
      if (site.free < result.length)
        continue;
      gap::Site vote{site.p, result.length, 1};
      choices[any].sites.push_back(vote);
      if (site.linked == result.length) {
        choices[bound].sites.push_back(vote);
        if (initial == missing) {
          initial = text[site.p];
          article = page(site.p);
        } else {
          new_page |= page(site.p) != article;
          new_y |= text[site.p] != initial;
        }
      } else
        choices[different].sites.push_back(vote);
    }
    result.pages = new_page;
    result.varied = new_y;
    for (Id k = 0; k < controls; ++k)
      result.candidates[k] = voter.count(text, choices[k]);
    auto &a = result.candidates;
    if (a[bound].empty() || a[bound].n + a[different].n != a[any].n ||
        result.repeats < 2 || result.length - result.repeats <= w)
      throw std::runtime_error("Incompatible changes");
    return result;
  }

  gap::Decision last(Span prompt, Id width) const {
    auto n = Id(prompt.size());
    if (width + 2 > std::min(n, gap::longest))
      return {};
    gap::Recent recent;
    for (Id i = n - std::min(n, gap::longest); i < n; ++i)
      recent.add(index.ending(prompt.first(i + 1)));
    gap::Search search(text);
    auto vote = search.write(0, prompt, width, gap::plan(recent, width, n));
    return vote.choices[gap::final];
  }
};
} // namespace linked_positions
