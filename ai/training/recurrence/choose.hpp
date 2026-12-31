#pragma once
#include "matrix.hpp"
#include <unordered_map>

using Proposal = std::array<Id, horizon>;
constexpr Id slot = 1u << 31;

Proposal expand(const Corpus &corpus, Occurrence s, Id width) {
  // Width zero keeps exactly the training words. Otherwise substitute
  // *positions of X*, preserving the words on both sides of its first return.
  Proposal words;
  for (Id i = 0; i < horizon; i++) {
    if (!width || i < s.step)
      words[i] = s.at(corpus, i);
    else if (i < s.step + width)
      words[i] = slot + (i - s.step);
    else
      words[i] = s.at(corpus, i - width + s.width);
  }
  return words;
}

struct Choice {
  Id count = 0, first = 0;
  bool tied = false;
};
struct Ballot {
  Choice whole, column;
};

struct ProposalHash {
  size_t operator()(Proposal p) const {
    size_t h = 1;
    for (auto w : p)
      h = h * 1000003 + w;
    return h;
  }
};

template <class K, class H>
Choice mode(const std::unordered_map<K, Choice, H> &counts) {
  Choice result;
  for (auto &[key, c] : counts) {
    if (c.count > result.count)
      result = c;
    else if (c.count == result.count) {
      result.first = std::min(c.first, result.first);
      result.tied = true;
    }
  }
  return result;
}

Ballot choose(const Corpus &c, const Matrix &m, Line positions, Id width) {
  std::unordered_map<Proposal, Choice, ProposalHash> votes;
  for (Id p : positions) {
    auto &v = votes[expand(c, m.sites[p], width)];
    if (!v.count++)
      v.first = p;
  }
  // For the second rule discard proposals that did not write the chosen
  // symbol and proceed to the next position without seeing the reference.
  std::vector<decltype(votes)::const_iterator> active;
  for (auto i = votes.cbegin(); i != votes.cend(); i++)
    active.push_back(i);
  bool tied = false;
  for (Id j = 0; j < horizon && active.size() > 1; j++) {
    std::unordered_map<Id, Choice> column;
    for (auto i : active) {
      auto &v = column[i->first[j]];
      auto obs = i->second;
      if (!v.count || obs.first < v.first)
        v.first = obs.first;
      v.count += obs.count;
    }
    auto decision = mode(column);
    tied |= decision.tied;
    auto w = expand(c, m.sites[decision.first], width)[j];
    std::erase_if(active, [j, w](auto i) { return i->first[j] != w; });
  }
  if (active.size() != 1)
    throw std::runtime_error("Incomplete choice");
  Choice columns = active[0]->second;
  columns.tied = tied;
  return {mode(votes), columns};
}

struct Tally {
  Id n = 0, pages = 0, repeats = 0;
  Ballot literal, moved;
};
struct Alignment {
  Id frame, width;
  Text left, right;
  auto operator<=>(const Alignment &) const = default;
  Alignment(Match a, Line p)
      : frame(a.frame), width(a.width),
        left(p.begin() + a.width, p.begin() + a.width + a.b),
        right(p.end() - a.c, p.end()) {}
  bool admits(Line d) const {
    return d.size() >= left.size() + right.size() &&
           std::equal(left.begin(), left.end(), d.begin()) &&
           std::equal(right.rbegin(), right.rend(), d.rbegin());
  }
};

Tally decide(const Corpus &c, const Matrix &m, const Alignment &a) {
  Tally result;
  Text positions;
  Id last = 0;
  auto members = m.members(a.frame);
  Id offset = m.groups[a.frame].offset;
  for (Id i = 0; i < members.size(); i++) {
    auto s = members[i];
    if (!a.admits(s.before(c)))
      continue;
    if (!result.n || last != s.row)
      result.pages++;
    ++result.n;
    last = s.row;
    result.repeats += s.step < horizon;
    positions.push_back(offset + i);
  }
  result.literal = choose(c, m, positions, 0);
  result.moved = choose(c, m, positions, a.width);
  return result;
}
