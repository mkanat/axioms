// Count identical endings and paired extensions. An occurrence contributes
// a single vote. The earliest contributing source breaks ties.
#pragma once
#include "position.hpp"
#include <unordered_map>

namespace revision {
struct Occurrences {
  Span positions;
  Id left = 0, right = 0;
};
struct Matches {
  Occurrences one{}, three{};
};

template <class Key>
inline Span equal(Span candidates, Id value, const Key &key) {
  return Span(std::ranges::equal_range(candidates, value, {}, key));
}

struct Posting {
  File<Id> counts, positions;
  Posting(const Path &folder, const std::string &kind, const Text &text)
      : counts(folder / (kind + ".counts")),
        positions(folder / (kind + ".positions")) {
    require(counts.size() > 2 && !counts[1] &&
                counts[counts.size() - 1] == positions.size() &&
                positions.size() == text.tokens(),
            "Bad occurrence table");
  }

  Span occurrences(Id last) const {
    if (!last || last >= counts.size() - 1)
      return {};
    return positions.view().subspan(counts[last],
                                    counts[last + 1] - counts[last]);
  }

  // Read the longest matching ending or just report its extent.
  Occurrences ending(Span text, Span prefix) const {
    Span at = occurrences(prefix.back());
    if (at.empty())
      return {};
    Id w = 1;
    while (w < prefix.size()) {
      Id z = prefix[prefix.size() - 1 - w];
      Span candidate = equal(at, z, [&](Id p) { return text[p - w]; });
      if (candidate.empty())
        break;
      at = candidate;
      ++w;
    }
    return {at, w, 0};
  }
};

inline bool three(Span at, const Text &source) {
  if (at.size() < 3)
    return false;
  auto range = [&](Id p) {
    Id row = source.row_at(p);
    return std::pair(source.starts[row], source.starts[row + 1]);
  };
  auto in = [](auto range, Id p) {
    return p >= range.first && p < range.second;
  };
  auto first = range(at.front()), second = std::pair<Id, Id>{};
  for (Id p : at) {
    if (!in(first, p)) {
      if (!second.second)
        second = range(p);
      else if (!in(second, p))
        return true;
    }
  }
  return false;
}

struct Nominee {
  Reply key;
  Id p;
  auto operator<=>(const Nominee &) const = default;
};
struct Winner {
  Id p{}, support{}, flags{};
  Reply key = abstention();
  bool tied() const { return flags & 1; }
};
struct Counted {
  Winner whole, column;
};

// All proposals must be sorted lexicographically before these two counts.
// This preserves the original position tie rule even in nested column votes.
inline std::span<const Nominee> choose(std::span<const Nominee> at, Id d,
                                       bool &tie) {
  std::span<const Nominee> best{};
  Id earliest = missing;
  for (Id start = 0; start < at.size();) {
    Id p = at[start].p, end = start + 1;
    while (end < at.size() &&
           (d == horizon ? at[start].key == at[end].key
                         : at[start].key[d] == at[end].key[d])) {
      p = std::min(p, at[end].p);
      ++end;
    }
    Id n = end - start;
    if (n > best.size()) {
      best = at.subspan(start, n);
      earliest = p;
      tie = false;
    } else if (n == best.size()) {
      tie = true;
      if (p < earliest) {
        earliest = p;
        best = at.subspan(start, n);
      }
    }
    start = end;
  }
  return best;
}

inline Counted tally(std::vector<Nominee> &votes) {
  if (votes.empty())
    throw std::runtime_error("Cannot count empty panel");
  std::sort(votes.begin(), votes.end());
  bool tie = false;
  auto whole = choose(votes, horizon, tie);
  Winner row{whole.front().p, Id(whole.size()), Id(tie), whole.front().key};
  std::span<const Nominee> at(votes);
  Id support = 0, flags = 0;
  for (Id d = 0; d < horizon; ++d) {
    at = choose(at, d, tie);
    if (!d)
      support = at.size();
    flags |= Id(tie) | (Id(!d && tie) << 1);
    if (!at.front().key[d] || at.size() == 1)
      break;
  }
  return {row, {at.front().p, support, flags, at.front().key}};
}

struct Poll {
  Counted raw{}, movable{}, rotated{};
};
struct Panel {
  Id n{}, left{}, right{};
  Poll poll{};
  bool valid() const { return n != 0; }
};
struct Ballots {
  Panel literal{}, one{}, three{};
};

class Archive {
public:
  Leads data;

private:
  Posting literal, paired;
  File<Id> next;
  File<Byte> states;
  using Cache = std::unordered_map<Count, Poll>;
  Cache past, joint;
  std::vector<Nominee> votes;

  Matches meeting(Span prefix, Span tail, Byte state) const {
    Matches out;
    auto at = equal(paired.occurrences(prefix.back()), state,
                    [&](Id p) { return Id(states[p]); });
    if (at.empty())
      return out;

    Id l = 1, r = 0;
    bool enough = at.size() >= 3;
    for (Id step = 0; step < horizon * 2 - 1; ++step) {
      const bool right = step % 2 == 0;
      if (right && r > tail.size())
        continue;
      if (!right && l > prefix.size())
        continue;
      Id value = right
                     ? (r == tail.size() ? 0 : tail[r])
                     : (l == prefix.size() ? 0 : prefix[prefix.size() - l - 1]);
      Span live = right
                      ? equal(at, value,
                              [&](Id p) { return data.old.words[next[p] + r]; })
                      : equal(at, value,
                              [&](Id p) { return data.current.words[p - l]; });
      if (live.empty())
        break;
      if (right)
        ++r;
      else
        ++l;
      bool previous = !out.one.positions.empty() && live.size() == at.size();
      at = live;
      out.one = {at, l, r};
      if (enough && !previous)
        enough = three(at, data.current);
      if (enough)
        out.three = out.one;
    }
    return out;
  }

  Panel panel(const Occurrences &group, bool pair) {
    if (group.positions.empty())
      return {};
    Panel out{Id(group.positions.size()), group.left, group.right};
    // Equal groups refer to exactly the same training sites. Teaching a
    // new rule never changes an earlier record or its ballot.
    Id first = group.positions.front();
    Count key = (Count(first) << 32) | out.n;
    auto &cache = pair ? joint : past;
    constexpr Id minimum = 128;
    if (out.n >= minimum) {
      auto it = cache.find(key);
      if (it != cache.end()) {
        out.poll = it->second;
        return out;
      }
    }
    votes.clear();
    if (votes.capacity() < out.n)
      votes.reserve(out.n);
    for (Id p : group.positions)
      votes.push_back({prose::after(data.current.words.view(), p), p});
    out.poll.raw = tally(votes);
    if (pair) {
      for (auto &vote : votes)
        vote.key = adapt(vote.p, vote.key);
      out.poll.movable = tally(votes);
      if (votes.size() == 1)
        out.poll.rotated = out.poll.movable;
      else {
        std::ranges::sort(votes, {}, &Nominee::p);
        // Permute which prior tail accompanies an actual continuation.
        // Every current literal vote and every matched column is fixed.
        for (Id k = 0; k < votes.size(); ++k) {
          auto &vote = votes[k];
          auto other = votes[(k + 1) % votes.size()].p;
          vote.key =
              adapt(other, prose::after(data.current.words.view(), vote.p));
        }
        out.poll.rotated = tally(votes);
      }
    }
    if (out.n >= minimum)
      cache.emplace(key, out.poll);
    return out;
  }

public:
  explicit Archive(const Path &folder)
      : data(folder), literal(folder, "current", data.current),
        paired(folder, "pair", data.current), next(folder / "next"),
        states(folder / "states") {
    require(next.size() == data.current.words.size() &&
                states.size() == next.size(),
            "Training pointers disagree");
  }
  Reply adapt(Id p, const Reply &words) const {
    Id age = states[p] ? states[p] - 1 : 0;
    return recipe(words, data.old.words.view().subspan(next[p]), age);
  }
  Id join(Span prefix, Span tail, Id age) const {
    // An unpaired comparison. Which position in this old passage
    // joins the new text by the largest Collection in current leads?
    auto left = prefix.last(std::min<size_t>(prefix.size(), horizon));
    std::array<Id, horizon * 2> sentence;
    std::ranges::copy(left, sentence.begin());
    std::tuple<Id, Id, size_t, Id> best{};
    Id result = missing;
    for (Id i = 0; i <= reach && i < tail.size(); ++i)
      for (Id n = 1; n <= horizon && i + n <= tail.size(); ++n) {
        sentence[left.size() + n - 1] = tail[i + n - 1];
        auto observed = literal.ending(data.current.words.view(),
                                       Span(sentence).first(left.size() + n));
        if (observed.left <= n)
          break;
        auto rank =
            std::tuple(observed.left, std::min(n, observed.left - n),
                       observed.positions.size(), missing - distance(age, i));
        if (rank > best) {
          best = rank;
          result = i;
        }
      }
    return result;
  }
  Id old_origin(Id p) const { return next[p]; }
  Panel current_only(Span prefix) {
    return panel(literal.ending(data.current.words.view(), prefix), false);
  }
  Ballots ask(Span prefix, Span tail, Byte state) {
    require(!prefix.empty(), "Empty opening");
    Ballots out;
    out.literal = current_only(prefix);
    auto matches = meeting(prefix, tail, state);
    out.one = panel(matches.one, true);
    if (matches.three.left == matches.one.left &&
        matches.three.right == matches.one.right)
      out.three = out.one;
    else
      out.three = panel(matches.three, true);
    return out;
  }
};
} // namespace revision
