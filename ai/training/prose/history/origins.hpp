// Align all occurrences with the same last Mass, keeping the longest
// uninterrupted Collection ending there. Never match across a paragraph.
#pragma once
#include "history.hpp"

namespace history {
struct Site {
  Id position, row;
};
struct Match {
  Id width = 0;
  std::vector<Site> sites;
  void reset() {
    width = 0;
    sites.clear();
  }
  void add(Id w, Site p) {
    if (width > w)
      return;
    if (width < w) {
      width = w;
      sites.clear();
    }
    sites.push_back(p);
  }
};

struct Positions {
  std::unordered_map<Id, std::vector<Site>> seen;
  void add(View text, Id start, Id stop, Id row) {
    for (Id p = start; p < stop; ++p)
      seen[text[p]].push_back({p, row});
  }
  void match(View prefix, View history, Match &result,
             Match *partial = nullptr) const {
    result.reset();
    if (partial)
      partial->reset();
    auto it = seen.find(prefix.back());
    if (it == seen.end())
      return;
    for (Site s : it->second) {
      Id w = 1;
      while (w < prefix.size() &&
             history[s.position - w] == prefix[prefix.size() - 1 - w])
        ++w;
      if (partial)
        partial->add(w, s);
      if (!partial || s.position + horizon < history.size())
        result.add(w, s);
    }
  }
};

struct Winner {
  Id votes = 0, first = 0;
  bool tie = false;
  bool better(Id n, Id p) {
    if (n < votes)
      return false;
    tie = n == votes;
    if (tie && p >= first)
      return false;
    votes = n;
    first = p;
    return true;
  }
};

struct Offer {
  Tail words;
  Id p;
};

struct Vote {
  std::vector<Offer> ballot;

  Reply tally(View text, const Match &m, const Match &n, Id count = horizon) {
    Reply result{};
    result.width = std::max(m.width, n.width);
    if (!result.width)
      return result;
    ballot.clear();
    Id last = missing;
    for (const Match *group : {&m, &n}) {
      if (group->width != result.width)
        continue;
      for (Site site : group->sites) {
        result.pages += site.row != last;
        last = site.row;
        ballot.push_back({read(text, site.position, count), site.position});
      }
    }
    result.n = ballot.size();
    if (result.n == 1) {
      result.whole = result.column = ballot.front().p;
      result.votes = result.first_votes = 1;
      return result;
    }
    std::sort(ballot.begin(), ballot.end(), [](auto &a, auto &b) {
      if (a.words == b.words)
        return a.p < b.p;
      return a.words < b.words;
    });
    Winner whole;
    for (Id i = 0, j; i < ballot.size(); i = j) {
      for (j = i + 1; j < ballot.size() && ballot[j].words == ballot[i].words;
           ++j) {
      }
      whole.better(j - i, ballot[i].p);
    }
    result.whole = whole.first;
    result.votes = whole.votes;
    result.flags = whole.tie;
    Id lo = 0, hi = ballot.size();
    for (Id d = 0; d < horizon; ++d) {
      Winner column;
      Id begin = lo, stop = hi;
      for (Id i = lo, j; i < hi; i = j) {
        Id earliest = ballot[i].p;
        for (j = i + 1; j < hi && ballot[j].words[d] == ballot[i].words[d]; ++j)
          earliest = std::min(earliest, ballot[j].p);
        if (column.better(j - i, earliest)) {
          begin = i;
          stop = j;
        }
      }
      if (!d)
        result.first_votes = column.votes;
      if (column.tie)
        result.flags |= d ? 2 : 6;
      result.column = column.first;
      lo = begin;
      hi = stop;
      if (d + 1 == count || !ballot[lo].words[d] || hi == lo + 1)
        break;
    }
    return result;
  }
  Reply best(View text, const Match &m, const Match &n, const Reply &a,
             const Reply &b) {
    if (m.width != n.width || !m.width)
      return m.width > n.width ? a : b;
    return tally(text, m, n);
  }
};

struct Direct {
  Positions prior, same;
  Match earlier, within, any, control;
  Vote voter;
  void reset() { prior.seen.clear(); }
  void start() { same.seen.clear(); }

  Local observe(View visible, Id begin, Id row) {
    Id p = visible.size() - 1;
    if (p > begin)
      same.add(visible, p - 1, p, row);
    View q = visible.subspan(begin);
    prior.match(q, visible, earlier);
    same.match(q, visible, within, &any);
    Local result{};
    result.prior = voter.tally(visible, earlier, {});
    result.same = voter.tally(visible, within, {});
    result.both =
        voter.best(visible, earlier, within, result.prior, result.same);
    auto short_vote = voter.tally(visible, any, {}, 1);
    result.short_same = {short_vote.width, short_vote.column};
    auto joint = earlier.width == any.width && earlier.width
                     ? voter.tally(visible, earlier, any, 1)
                 : earlier.width > any.width ? result.prior
                                             : short_vote;
    result.short_both = {joint.width, joint.column};
    return result;
  }
  Reply other(View prefix, View observations, const Positions &index) {
    index.match(prefix, observations, control);
    return voter.tally(observations, control, {});
  }
};
} // namespace history
