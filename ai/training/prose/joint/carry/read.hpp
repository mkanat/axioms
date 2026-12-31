// A remembered pair of positions can continue to identify observations
// even when the writer has just used a word absent from training.
#pragma once
#include "../exchange/transfer.hpp"
#include <map>

namespace carry {
using namespace prose;
constexpr Id depth = 12;
using Tail = std::array<Id, depth>;
enum Kind : Id {
  designated,
  free_last,
  unlinked,
  strict,
  incidental,
  other,
  exact,
  donor,
  donor_replace,
  after_vote,
  always,
  supported,
  kinds
};
constexpr std::array labels{"designated", "free",       "unlinked",
                            "strict",     "incidental", "other",
                            "exact",      "donor",      "donor_replace",
                            "after_vote", "always",     "supported"};
static_assert(labels.size() == kinds);

struct Witness {
  Id site, d, y, article, groups;
  bool has(Kind k) const { return groups & (1u << k); }
  void add(Kind k) { groups |= 1u << k; }
};
struct Reply {
  Id n = 0, left = 0, p = 0, y = 0, marks = 0;
  Tail words{};
};
struct Record {
  Id i = 0, extra = 0, x = 0, fixed_x = 0, fixed_y = 0, sites = 0;
  std::array<Reply, kinds> vote{};
};
static_assert(sizeof(Witness) == 5 * sizeof(Id));
static_assert(sizeof(Record) == (6 + kinds * (5 + depth)) * sizeof(Id));

inline bool varied(const std::vector<Witness> &v, Span text, Id j) {
  placement::Evidence proof;
  Witness first{};
  for (auto &s : v) {
    if (text[s.site + j] != s.y)
      continue;
    if (!first.site)
      first = s;
    proof.add(s.y != first.y, s.article != first.article);
  }
  return proof.varied();
}

// Surviving sites are always in training order. The first final survivor
// identifies the Y against which even an earlier mark can be checked.
inline Reply write(std::vector<Witness> v, Span text, Id extra, Id x, Kind k) {
  Reply out;
  out.n = v.size();
  if (!out.n)
    return out;
  for (Id j = 0; j < depth; ++j) {
    Id offset = extra + j + 1;
    bool mark = k == always || (k == supported && varied(v, text, offset));
    auto code = [&](const Witness &s) {
      Id w = text[s.site + offset];
      return mark && w == s.y ? missing : w;
    };
    std::map<Id, Id> votes;
    Id most = 0;
    for (auto &s : v)
      most = std::max(most, ++votes[code(s)]);
    auto first = std::ranges::find_if(
        v, [&](const auto &s) { return votes.at(code(s)) == most; });
    Id win = code(*first);
    std::erase_if(v, [&](const auto &s) { return code(s) != win; });
    if (win == missing) {
      out.marks |= 1u << j;
      out.words[j] = x;
    } else {
      out.words[j] = win;
      if (!win)
        break;
    }
  }
  out.left = v.size();
  out.p = v.front().site;
  out.y = v.front().y;
  if (k == after_vote || k == donor_replace) {
    for (Id j = 0; j < depth; ++j)
      if (out.words[j] == out.y) {
        out.words[j] = x;
        out.marks |= 1u << j;
      }
  }
  return out;
}

struct Construct {
  Span text;
  std::vector<Witness> ledger;

  template <class Page>
  Record issue(const placement::Record &a, Span prompt,
               std::vector<gap::Site> &sites, const Page &page) {
    require(sites.size() == a.n && a.accepted() && a.mask,
            "Unconfirmed alignment");
    Record b{};
    b.i = a.number;
    b.extra = std::countr_zero(a.mask) + 1;
    b.x = a.x;
    auto inserted = a.transferred(text);
    require(b.extra <= horizon && inserted[b.extra - 1] == b.x &&
                a.d <= a.length && prompt.size() >= a.length &&
                prompt[prompt.size() - a.d] == b.x,
            "Missing initial return");
    auto fixed = [&](Id token) -> Id {
      auto suffix = prompt.last(a.length);
      return std::ranges::count(suffix, token) - Id(token == b.x) +
             std::count(inserted.begin(), inserted.begin() + b.extra - 1,
                        token);
    };
    b.fixed_x = fixed(a.x);
    ledger.clear();
    std::ranges::sort(sites, {}, &gap::Site::p);
    Id previous = 0;
    for (auto s : sites) {
      require(s.p > previous && s.length == a.length && s.d >= 2,
              "Unexpected site");
      previous = s.p;
      if (prompt[prompt.size() - s.d] != a.x)
        continue;
      placement::Placement c(text, s);
      if (!std::equal(inserted.begin(), inserted.begin() + b.extra - 1,
                      c.words.begin()))
        continue;
      Id last = c.words[b.extra - 1];
      if (!last || last == a.x)
        continue;
      Witness item{s.p, s.d, c.y, page(s.p), 0};
      if (s.d != a.d) {
        if (last != c.y)
          continue;
        item.add(other);
      } else {
        item.add(free_last);
        if (last != c.y)
          item.add(unlinked);
        else {
          item.add(designated);
          auto n = fixed(item.y);
          b.fixed_y += bool(n);
          item.add((b.fixed_x || n) ? incidental : strict);
          if (c.mask == a.mask &&
              placement::replace(c.words, c.mask, a.x) == inserted)
            item.add(exact);
          if (s.p == a.site) {
            require(item.has(exact) && item.y == a.y, "Lost the first donor");
            item.add(donor);
          }
        }
      }
      ledger.push_back(item);
    }
    b.sites = ledger.size();
    for (Id k = 0; k < kinds; ++k) {
      auto group = k == donor_replace ? donor
                   : k >= after_vote  ? designated
                                      : Kind(k);
      std::vector<Witness> v;
      for (auto &s : ledger)
        if (s.has(group))
          v.push_back(s);
      b.vote[k] = write(std::move(v), text, b.extra, b.x, Kind(k));
    }
    auto &v = b.vote;
    require(v[designated].n && v[exact].n == a.exact.count && v[donor].n == 1 &&
                v[free_last].n == v[designated].n + v[unlinked].n &&
                v[designated].n == v[strict].n + v[incidental].n &&
                v[free_last].n + v[other].n == b.sites &&
                std::equal(inserted.begin() + b.extra, inserted.end(),
                           v[donor_replace].words.begin()) &&
                v[designated].p == v[after_vote].p,
            "Incompatible votes");
    return b;
  }
};
} // namespace carry
