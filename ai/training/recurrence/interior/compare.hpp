// Compare two residual Collections. Position zero here is the first Mass
// *inside* both trimmed edges. Trimming the same number of positions on
// each side preserves both original signed displacements.
#pragma once
#include "../choose.hpp"
#include <limits>

namespace interior {
using Rank = std::array<Id, 4>;
struct Similarity {
  Id masses = 0, left = 0, right = 0, slide = 0, flip_left = 0, flip_right = 0,
     flip_slide = 0;
  Rank combined() const {
    return {slide, std::max(left, right), std::min(left, right)};
  }
  Rank reflected() const {
    return {flip_slide, std::max(flip_left, flip_right),
            std::min(flip_left, flip_right)};
  }
};

struct Positions {
  Text at;
  Id used = 0;
};

class Origins {
  Id m;
  std::unordered_map<Id, Positions> where;
  Text straight, reflected;

public:
  explicit Origins(Line x) : m(x.size()) {
    for (Id i = 0; i < m; ++i)
      where[x[i]].at.push_back(i);
  }

  Similarity compare(Line y) {
    Id n = y.size();
    Similarity s;
    if (!n || !m)
      return s;
    for (auto &[word, pos] : where)
      pos.used = 0;
    straight.assign(n + m - 1, 0);
    reflected.assign(n + m - 1, 0);
    for (Id j = 0; j < n; ++j) {
      auto found = where.find(y[j]);
      if (found == where.end())
        continue;
      auto &pos = found->second;
      if (pos.used++ < pos.at.size())
        ++s.masses;
      for (Id i : pos.at) {
        // Recenter on this occurrence in each interval. At a fixed j-i
        // the same query or donor position cannot be counted twice.
        Id delta = m - 1 - i;
        s.slide = std::max(s.slide, ++straight[delta + j]);
        s.flip_slide = std::max(s.flip_slide, ++reflected[delta + (n - 1 - j)]);
      }
    }
    s.left = straight[m - 1];
    s.right = straight[n - 1];
    s.flip_left = reflected[m - 1];
    s.flip_right = reflected[n - 1];
    return s;
  }
};

struct Edges {
  Id b, c;
  Line inside(Line p, Id extra = 0) const {
    if (p.size() <= b + c + 2 * extra)
      return {};
    return p.subspan(b + extra, p.size() - b - c - 2 * extra);
  }

  // Return all longest left/right extensions independently, stopping
  // before they enter the other required anchor.
  Edges extend(Line p, Line d) const {
    Id n = std::min(p.size(), d.size());
    Id x = b, z = c;
    while (x + c < n && p[x] == d[x])
      ++x;
    while (z + b < n && p[p.size() - 1 - z] == d[d.size() - 1 - z])
      ++z;
    return {x, z};
  }
};

struct Site {
  Id number, distance, support;
  Proposal proposal;
  Similarity all, deep;
};

constexpr const char *methods[] = {
    "edge",         "length",          "mass",      "left",
    "right",        "either",          "slide",     "reflect",
    "both",         "reverse",         "tie",       "matched",
    "matched_both", "matched_reverse", "deep_mass", "deep_both",
    "deep_reverse"};

Rank priority(const Site &s, Id rule) {
  auto &f = s.all;
  Id near = std::numeric_limits<Id>::max() - s.distance;
  switch (rule) {
  case 0:
    return {};
  case 1:
    return {near};
  case 2:
    return {f.masses};
  case 3:
    return {f.left};
  case 4:
    return {f.right};
  case 5:
    return {std::max(f.left, f.right)};
  case 6:
    return {f.slide};
  case 7:
    return {f.flip_slide};
  case 8:
    return f.combined();
  case 9:
    return f.reflected();
  case 10:
    return {s.support, f.slide, std::max(f.left, f.right),
            std::min(f.left, f.right)};
  case 11:
    return {f.masses, near};
  case 12:
    return {f.masses, near, f.slide, std::max(f.left, f.right)};
  case 13:
    return {f.masses, near, f.flip_slide, std::max(f.flip_left, f.flip_right)};
  case 14:
    return {s.deep.masses};
  case 15:
    return s.deep.combined();
  case 16:
    return s.deep.reflected();
  default:
    throw std::runtime_error("Unknown interior comparison");
  }
}

struct Verdict {
  Id n;
  Choice voter;
};
using Votes = std::unordered_map<Proposal, Choice, ProposalHash>;
Verdict choose(const std::vector<Site> &sites, Id rule, Votes &votes) {
  votes.clear();
  Rank top{};
  for (auto &x : sites)
    top = std::max(top, priority(x, rule));
  Id n = 0;
  for (auto &x : sites) {
    if (priority(x, rule) != top)
      continue;
    ++n;
    auto &v = votes[x.proposal];
    if (!v.count++)
      v.first = x.number;
  }
  if (!n)
    throw std::runtime_error("No vote");
  return {n, mode(votes)};
}

void report(std::ostream &out, Verdict v) {
  auto x = v.voter;
  out << '\t' << v.n << ' ' << x.count << ' ' << x.tied << ' ' << x.first;
}

// Keep only complete replies sharing the largest vote. The continuation
// inside each winner is still symbolic. An opening return and literal words
// cannot support each other until after the election.
constexpr const char *controls[] = {
    "tie_length",  "tie_mass",      "tie_either", "tie_slide",
    "tie_reverse", "tie_deep_mass", "tie_deep",   "tie_deep_reverse",
    "last",        "same_count",    "column",     "column_mass",
    "column_both", "column_reverse"};

Proposal first(const Site &x, Id n) {
  auto key = x.proposal;
  std::fill(key.begin() + n, key.end(), 0);
  return key;
}

void restrict_columns(const std::vector<Site> &entries, std::vector<Site> &kept,
                      Votes &votes) {
  for (Id n = 1; n < horizon; ++n) {
    votes.clear();
    for (auto &x : entries)
      ++votes[first(x, n)].count;
    Id length = 0;
    for (auto &x : kept)
      length = std::max(length, votes.at(first(x, n)).count);
    std::erase_if(kept, [&](const Site &x) {
      return votes.at(first(x, n)).count < length;
    });
  }
}

void controls_for(std::ostream &out, const std::vector<Site> &entries,
                  Verdict edge, Verdict tie, Votes &votes, bool empty) {
  if (!edge.voter.tied || empty) {
    for (size_t i = 0; i < std::size(controls); ++i)
      report(out, edge);
    return;
  }
  std::vector<Site> kept;
  for (auto &x : entries)
    if (x.support == edge.voter.count)
      kept.push_back(x);
  for (Id rule : {1u, 2u, 5u, 6u, 9u, 14u, 15u, 16u})
    report(out, choose(kept, rule, votes));
  // Two order controls. The second casts the same number of individual
  // ballots as the positional treatment from the start of the tied pool.
  report(out, {1, {1, kept.back().number, false}});
  if (tie.n > kept.size())
    throw std::runtime_error("Too many tied votes");
  std::vector<Site> initial(kept.begin(), kept.begin() + tie.n);
  report(out, choose(initial, 0, votes));
  restrict_columns(entries, kept, votes);
  for (Id rule : {0u, 2u, 8u, 9u})
    report(out, choose(kept, rule, votes));
}

} // namespace interior
