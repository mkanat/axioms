// Count whole replies as written or with open positions referring to the
// supplied text. Every example belongs to exactly one article for this role.
#pragma once
#include "context.hpp"

namespace describe {
using Rank = std::pair<Id, Id>;
struct Transfer {
  Answer words, shape;
  uint32_t changes = 0;
  explicit Transfer(const Example &example, const Around &now,
                    std::span<const uint8_t> letters)
      : words(example.words), shape(words) {
    for (Id i = 0; i < example.n; ++i) {
      int offset = example.marks[i];
      Id value = now.at(offset);
      if (!value || !letters[value])
        continue;
      changes |= uint32_t(words[i] != value) << i;
      words[i] = value;
      shape[i] = marker + flank + offset;
    }
  }
};
struct Strength {
  Rank exact, flexible;
};
inline Rank order(Id left, Id right) {
  return {left + right, std::min(left, right)};
}
inline Id contacts(const Margin &a, const Margin &b) {
  Id n = 0;
  while (n < flank && a[n] == b[n]) {
    if (!a[n++])
      break;
  }
  return n;
}
inline Rank exact(const Example &e, const Around &r) {
  return order(contacts(e.sites.left, r.left),
               contacts(e.sites.right, r.right));
}
inline bool can_move(const Example &e, const Around &r, Cells known,
                     std::span<const uint8_t> letters) {
  if (e.n < known.size())
    return false;
  for (Id i = 0; i < known.size(); ++i) {
    Id word = r.at(e.marks[i]);
    if ((word && letters[word] ? word : e.words[i]) != known[i])
      return false;
  }
  return true;
}
inline Strength agreements(const Example &e, const Around &now,
                           std::span<const uint8_t> letters) {
  std::array<Id, 2> tight{}, open{};
  for (Id side = 0; side < 2; ++side) {
    auto &u = side ? e.sites.right : e.sites.left;
    auto &v = side ? now.right : now.left;
    bool same = true;
    for (Id k = 0; k < flank; ++k) {
      if (u[k] == v[k]) {
        tight[side] += same;
        ++open[side];
        if (!u[k])
          break; // Count Start or End once.
        continue;
      }
      if (!v[k] || !letters[v[k]])
        break;
      int delta = (side ? 1 : -1) * (int(k) + 1);
      if (std::ranges::find(e.marks, delta) == e.marks.end())
        break;
      same = false; // The changed token contributes no literal agreement.
    }
  }
  return {order(tight[0], tight[1]), order(open[0], open[1])};
}
struct Support {
  Id votes = 0;
  uint32_t changed = 0, varied = 0;
  const Example *first = nullptr;
  Answer chosen{};
  void add(const Example &e, const Answer &words, uint32_t edits) {
    if (!votes) {
      first = &e;
      chosen = words;
      changed = edits;
    } else if (changed != varied) {
      for (uint32_t bits = changed & ~varied; bits; bits &= bits - 1) {
        Id k = std::countr_zero(bits);
        if (first->words[k] != e.words[k])
          varied |= 1u << k;
      }
    }
    ++votes;
  }
  bool placed(Id cut) const {
    if (cut >= ceiling)
      return false;
    uint32_t future = changed & (UINT32_MAX << cut);
    return future && (varied & future) == future;
  }
};
struct Winner {
  Rank quality{};
  Id total = 0;
  Support leading{};
  bool tied = false;
  Winner original() const {
    auto result = *this;
    if (leading.first)
      result.leading.chosen = leading.first->words;
    return result;
  }
};
struct Poll {
  Rank best{};
  Id n = 0;
  std::map<Answer, Support> votes;
  void add(Rank rank, const Example &e, const Answer &shape,
           const Answer &words, uint32_t edits) {
    if (n && rank < best)
      return;
    if (rank > best) {
      best = rank;
      votes.clear();
      n = 0;
    }
    ++n;
    votes[shape].add(e, words, edits);
  }
  Winner winner() const {
    Winner w{best, n};
    for (auto &[key, candidate] : votes) {
      if (candidate.votes > w.leading.votes) {
        w.leading = candidate;
        w.tied = false;
      } else if (candidate.votes == w.leading.votes) {
        w.tied = true;
        if (candidate.first->page < w.leading.first->page)
          w.leading = candidate;
      }
    }
    return w;
  }
};
struct Nomination {
  const Candidate *candidate = nullptr;
  const Entry *entry = nullptr;
  Id start = 0;
  Winner reply{};
  bool supplied() const { return entry && reply.total; }
  auto priority() const {
    auto &c = *entry;
    return std::tuple{reply.leading.votes, c.n, width(c.role.x), none - start,
                      reply.leading.first ? none - reply.leading.first->page
                                          : none};
  }
  bool stronger(const Nomination &b) const {
    if (!b.supplied())
      return true;
    if (reply.quality != b.reply.quality)
      return reply.quality > b.reply.quality;
    auto weighted = [](const Entry &f, const Entry &g) {
      return uint64_t(f.pages_at_shape) * (g.x + g.y);
    };
    auto p = weighted(*entry, *b.entry), q = weighted(*b.entry, *entry);
    if (p != q)
      return p > q;
    return priority() > b.priority();
  }
  void accept(const Nomination &other) {
    if (other.supplied() && other.stronger(*this))
      *this = other;
  }
};
struct Vote {
  Poll tight, flexible, plain, after, all;
  void collect(const Candidate &c, const Around &here, Cells prefix_words,
               std::span<const uint8_t> letters, bool controls) {
    for (const auto &e : c.donors) {
      bool raw = controls && prefix(e.words, prefix_words);
      bool valid = can_move(e, here, prefix_words, letters);
      if (!raw && !valid)
        continue;
      auto [fixed, mobile] = controls && valid ? agreements(e, here, letters)
                                               : Strength{exact(e, here), {}};
      if (raw)
        plain.add(fixed, e, e.words, e.words, 0);
      if (!valid || (!controls && fixed < tight.best))
        continue;
      Transfer proposal(e, here, letters);
      tight.add(fixed, e, proposal.shape, proposal.words, proposal.changes);
      if (!controls)
        continue;
      flexible.add(mobile, e, proposal.shape, proposal.words, proposal.changes);
      after.add(fixed, e, proposal.words, proposal.words, proposal.changes);
      all.add({}, e, proposal.shape, proposal.words, proposal.changes);
    }
  }
};
} // namespace describe
