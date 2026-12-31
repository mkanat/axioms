// Start at the last visible Mass. Walk toward Start in both texts.
#pragma once
#include "votes.hpp"

namespace literal {

// Temporary positions for a vote can be shared by many openings. Emit the
// ordered copies in request order only after choosing all replies.
struct Archive {
  std::ofstream out;
  Wide offset;
  Archive(const Path &dir, Id worker)
      : out(dir / std::to_string(worker), std::ios::binary),
        offset(Wide(worker) << 56) {
    out.exceptions(std::ios::badbit | std::ios::failbit);
  }
  Wide append(View posts) {
    if (!std::is_sorted(posts.begin(), posts.end()))
      throw std::runtime_error("Unordered training witnesses");
    Wide start = offset;
    out.write(reinterpret_cast<const char *>(posts.data()), posts.size_bytes());
    offset += posts.size();
    return start;
  }
};

struct Writer {
  const Training &train;
  View visible;
  Ledger &one, &three;
  Archive log;
  Voter vote;
  Wide ballots = 0, sites = 0;
  Writer(const Training &t, View words, Ledger &a, Ledger &b, const Path &dir,
         Id id)
      : train(t), visible(words), one(a), three(b), log(dir, id), vote(t) {}

  Answer count(View posts, Id width) {
    ++ballots;
    sites += posts.size();
    auto r = vote.count(posts, width);
    return {r, r.compact() ? log.append(posts) : 0};
  }

  Id extent(Id pos, Id origin, Id width) const {
    while (visible[pos - width] &&
           visible[pos - width] == train.text[origin - width])
      ++width;
    return width;
  }

  // Once there is a single request and only a few sites left, compute
  // each site's maximum directly. The third-largest page maximum gives the
  // width for the second condition. Every qualifying occurrence then votes.
  void single(Batch q, View posts, Id width, bool paired) {
    std::array<Id, witness_limit> sizes, selected;
    std::array<Id, 3> best{};
    auto update = [&](Id w) {
      for (auto &b : best)
        if (w > b)
          std::swap(w, b);
    };
    Id previous = UINT32_MAX, top = 0;
    for (Id i = 0; i < posts.size(); ++i) {
      Id p = posts[i];
      if (paired) {
        Id page = train.pages.at(p);
        if (page != previous) {
          update(top);
          top = 0;
          previous = page;
        }
      }
      sizes[i] = extent(q.front().pos, p, width);
      top = std::max(top, sizes[i]);
    }
    update(top);
    auto choose = [&](Id n) {
      Id kept = 0;
      for (Id i = 0; i < posts.size(); ++i)
        if (sizes[i] >= n)
          selected[kept++] = posts[i];
      return count(View(selected.data(), kept), n);
    };
    auto result = choose(best[0]);
    one.put(q, result);
    if (paired) {
      if (!best[2])
        throw std::runtime_error("Lost third article");
      three.put(q, best[0] == best[2] ? result : choose(best[2]));
    }
  }

  void visit(Batch q, View posts, Id width, bool paired) {
    // All requests and all sites in this call agree on the same final
    // width Masses. With one remaining occurrence only the width can vary.
    if (posts.size() == 1) {
      if (paired)
        throw std::runtime_error("Single three-page site");
      for (auto &r : q) {
        Id w = extent(r.pos, posts[0], width);
        one.put({&r, 1}, count(posts, w));
      }
      return;
    }
    if (width >= 3) {
      if (q.size() == 1 && posts.size() <= witness_limit) {
        single(q, posts, width, paired);
        return;
      }
      // Pass through long common stretches without growing the call stack.
      for (;;) {
        Id w = visible[q.front().pos - width];
        if (!w || visible[q.back().pos - width] != w ||
            !std::all_of(posts.begin(), posts.end(),
                         [&](Id p) { return train.text[p - width] == w; }))
          break;
        ++width;
      }
    }
    Answer latest;
    auto reply = [&]() -> const Answer & {
      if (!latest.choice.width)
        latest = count(posts, width);
      return latest;
    };
    auto descend = [&](Batch child, View found) {
      bool enough = paired && train.pages.three(found);
      if (paired && !enough)
        three.put(child, reply());
      if (found.empty())
        one.put(child, reply());
      else
        visit(child, found, width + 1, enough);
    };
    auto before = [&](Id p) { return train.text[p - width]; };
    auto left = [&](Request z) { return visible[z.pos - width]; };
    auto stretch = [&](Id a, Id token) {
      Id b = a + 1;
      while (b < q.size() && left(q[b]) == token)
        ++b;
      return b;
    };
    if (width < 3) {
      // Already sorted by this position in the shared training index.
      auto begin = posts.begin();
      for (Id i = 0, j; i < q.size(); i = j) {
        Id token = left(q[i]);
        j = stretch(i, token);
        Batch part = q.subspan(i, j - i);
        if (!token)
          descend(part, {});
        else {
          auto subset =
              std::ranges::equal_range(begin, posts.end(), token, {}, before);
          begin = subset.end();
          descend(part, View(subset));
        }
      }
      return;
    }

    // Beyond the first three positions, group only sites for which there
    // is still a matching query. Preserve training order inside each group.
    struct Group {
      Batch q;
      std::vector<Id> positions;
    };
    std::vector<Group> groups;
    auto &mapping = vote.where;
    for (Id i = 0, j; i < q.size(); i = j) {
      Id token = left(q[i]);
      j = stretch(i, token);
      groups.push_back({q.subspan(i, j - i), {}});
      if (token && token < mapping.size())
        mapping[token] = groups.size();
    }
    for (Id p : posts) {
      Id index = mapping[before(p)];
      if (index)
        groups[index - 1].positions.push_back(p);
    }
    for (auto &g : groups) {
      Id token = left(g.q.front());
      if (token < mapping.size())
        mapping[token] = 0;
    }
    for (auto &g : groups)
      descend(g.q, g.positions);
  }

  void write(Batch q, View posts) {
    if (posts.empty())
      return;
    visit(q, posts, 1, train.pages.three(posts));
  }
};
} // namespace literal
