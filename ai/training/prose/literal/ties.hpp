// In a tie, ask which of the tied replies recurs at the next shorter
// ending. Release the leftmost required position one step at a time.
#pragma once
#include "recount.hpp"
#include <unordered_map>

namespace literal::ties {
using check::Bin;
using check::Words;
struct Alternative {
  Id whole, column, whole_first;
};
struct Both {
  Alternative one, three;
};
static_assert(sizeof(Both) == 6 * sizeof(Id));

struct Spelling {
  size_t operator()(const Words &w) const { return check::hash(w); }
};

struct Candidate {
  Id origin, width, first, offset;
  // A zero first count marks a first-column candidate. Positive counts
  // belong to complete answers and allow an additional first-count tie rule.
  bool column() const { return !first; }
};

class Fewer {
  const Training &train;
  View text;
  std::unordered_map<Id, std::vector<Id>> groups;
  std::vector<Id> frequency;
  std::vector<Candidate> options;

  Words reply(Id p) const {
    Words w{};
    for (Id &x : w)
      if (!(x = text[++p]))
        break;
    return w;
  }
  void append(Id p, Id width, Id votes) {
    groups[text[p + 1]].push_back(options.size());
    options.push_back({p, width, votes, Id(frequency.size())});
    frequency.resize(frequency.size() + width - 1);
  }

  // All positions in matches have the same last visible Mass and the same
  // proposed answer (or first word). Each candidate stores counts from width
  // w - 1 down through width 1, so a direct comparison resolves the tie.
  void fill(std::vector<Id> &matches, View requested) {
    if (requested.empty())
      return;
    if (matches.empty())
      throw std::runtime_error("Tied reply lost its own witness");
    Id maximum = 0;
    for (Id i : requested)
      maximum = std::max(maximum, options[i].width);
    bool direct = matches.size() <= 8 || (requested.size() <= 4 && maximum > 3);
    if (!direct && maximum > 3) {
      std::sort(matches.begin(), matches.end(), [&](Id p, Id q) {
        for (Id d = 1; d + 1 < maximum; ++d) {
          Id x = text[p - d], y = text[q - d];
          if (x != y)
            return x < y;
          if (!x)
            break;
        }
        return false;
      });
    }
    for (Id i : requested) {
      auto c = options[i];
      Id *a = frequency.data() + c.offset;
      if (direct) {
        for (Id p : matches)
          for (Id d = 0; d + 1 < c.width && text[p - d] == text[c.origin - d];
               ++d)
            ++a[c.width - 2 - d];
      } else {
        // Pair postings already order the first earlier spelling.
        View at = matches;
        a[c.width - 2] = at.size();
        for (Id d = 1; d + 1 < c.width; ++d) {
          at = View(std::ranges::equal_range(
              at, text[c.origin - d], {}, [&](Id p) { return text[p - d]; }));
          a[c.width - 2 - d] = at.size();
        }
      }
      if (!*a)
        throw std::runtime_error("Missing shorter agreement");
    }
  }

  void pair(Id last, Id next, View requests) {
    struct Joint {
      std::vector<Id> queries, sites;
    };
    std::unordered_map<Words, Joint, Spelling> same;
    Joint leading;
    for (Id i : requests) {
      const auto &c = options[i];
      if (c.column() || !next)
        leading.queries.push_back(i);
      else
        same[reply(c.origin)].queries.push_back(i);
    }
    auto accept = [&](Id p) {
      if (!leading.queries.empty())
        leading.sites.push_back(p);
      if (!same.empty()) {
        auto found = same.find(reply(p));
        if (found != same.end())
          found->second.sites.push_back(p);
      }
    };
    if (next) {
      auto hits = std::ranges::equal_range(train.occurrences(next), last, {},
                                           [&](Id p) { return text[p - 1]; });
      for (Id p : hits)
        accept(p - 1);
    } else {
      for (Id p : train.occurrences(last))
        if (!text[p + 1])
          accept(p);
    }
    fill(leading.sites, leading.queries);
    for (auto &[words, joint] : same)
      fill(joint.sites, joint.queries);
  }

  bool better(const Candidate &a, const Candidate &b, bool first) const {
    if (first && a.first != b.first)
      return a.first > b.first;
    for (Id d = 0; d + 1 < a.width; ++d) {
      Id u = frequency[a.offset + d], v = frequency[b.offset + d];
      if (u != v)
        return u > v;
    }
    return a.origin < b.origin;
  }

public:
  explicit Fewer(const Training &t) : train(t), text(t.text) {}
  size_t size() const { return options.size(); }
  bool full() const { return frequency.size() >= 3000000; }

  void collect(const Reply &r, View posts) {
    bool whole = r.flags & 1, first = r.flags & 4;
    std::unordered_map<Id, Bin> column;
    std::unordered_map<Words, Bin, Spelling> all;
    for (Id p : posts) {
      column[text[p + 1]].put(p);
      if (whole && r.votes > 1)
        all[reply(p)].put(p);
    }
    if (first)
      for (const auto &[x, b] : column)
        if (b.n == r.first_votes)
          append(b.first, r.width, 0);
    if (!whole)
      return;
    auto add = [&](Id p) { append(p, r.width, column.at(text[p + 1]).n); };
    if (r.votes == 1) {
      for (Id p : posts)
        add(p);
    } else {
      for (const auto &[w, b] : all)
        if (b.n == r.votes)
          add(b.first);
    }
  }
  void count(Id last) {
    for (const auto &[token, queries] : groups)
      pair(last, token, queries);
  }
  Alternative best(const Reply &r, Id start, Id stop) const {
    const Candidate *whole = nullptr, *column = nullptr, *priority = nullptr;
    for (Id i = start; i < stop; ++i) {
      const auto &c = options[i];
      if (c.column()) {
        if (!column || better(c, *column, false))
          column = &c;
      } else {
        if (!whole || better(c, *whole, false))
          whole = &c;
        if (!priority || better(c, *priority, true))
          priority = &c;
      }
    }
    if (bool(whole) != bool(r.flags & 1) || bool(column) != bool(r.flags & 4))
      throw std::runtime_error("Tied choices missing");
    return {whole ? whole->origin : r.whole, column ? column->origin : r.column,
            priority ? priority->origin : r.whole};
  }
};
// Once the first Mass is selected, resume the original column ballot
// on just the rows that supplied it. An earlier End is final.
inline Id finish(View t, View posts, const Reply &r, Id origin) {
  Id wanted = t[origin + 1];
  if (wanted == t[r.column + 1])
    return r.column;
  if (r.first_votes == 1 || !wanted)
    return origin;
  std::vector<Id> live;
  for (Id p : posts)
    if (t[p + 1] == wanted)
      live.push_back(p);
  if (live.size() != r.first_votes)
    throw std::runtime_error("Changed winning count");
  for (Id d = 2; d <= horizon && live.size() > 1; ++d) {
    std::unordered_map<Id, Bin> count;
    for (Id p : live)
      count[t[p + d]].put(p);
    Bin best{};
    for (const auto &[token, b] : count)
      if (b.n > best.n || (b.n == best.n && b.first < best.first)) {
        best = b;
        wanted = token;
      }
    origin = best.first;
    if (!wanted)
      break;
    std::erase_if(live, [&](Id p) { return t[p + d] != wanted; });
  }
  return origin;
}

} // namespace literal::ties
