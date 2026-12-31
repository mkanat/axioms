// Compare P X Q : P Y Q, P X Q : P Q and P Q : P Y Q. The near
// projection handles every unchanged suffix spanning that projection.
// Otherwise the far projection receives the appropriate shift.
#pragma once
#include "../gap/select.hpp"

namespace spacing {
using namespace prose;

enum Kind : Id { replace, prompt_longer, source_longer, shift, pooled, kinds };
constexpr std::array labels{"replace", "prompt", "source", "shift", "pooled"};
static_assert(labels.size() == kinds);

// Store K+1 as the length in every ballot. Then gap::Decision::depth() is
// the number K of equal positions, even when the two sequences differ in
// width. Distance d is one plus the literal matching suffix q.
struct Record {
  Id number = 0, minimum = 0, visits = 0, observations = 0;
  std::array<gap::Decision, kinds> choices{};
};
static_assert(sizeof(Record) == 34 * sizeof(Id));
static_assert(sizeof(gap::Site) == 3 * sizeof(Id));
inline bool sample(Id page) { return !(page * 11400714819323198485ULL >> 58); }

inline Id approve(const Record &r, const Literal &one, Kind k, bool whole) {
  gap::Answer offered{};
  offered.choices[gap::joint] = r.choices[k];
  return gap::choose(offered, one, whole)[gap::strict];
}

class Search {
  Span text;
  gap::Voter voter;
  std::array<gap::Election, kinds> elections;

  // Largest q chooses one canonical location among equivalent positions
  // differing only inside a run of identical Masses.
  Id literal(Span prompt, Id p) const {
    Id q = 0;
    while (q < prompt.size() && text[p - q] &&
           text[p - q] == prompt[prompt.size() - q - 1])
      ++q;
    return q;
  }

  void inspect(Span prompt, Id p, Id q, Id minimum, Kind kind) {
    Id drop_prompt = kind != source_longer;
    Id drop_source = kind != prompt_longer;
    Id n = prompt.size();
    Id k = q;
    if (!text[p - k] || n <= k)
      return;
    while (k + drop_prompt < n && text[p - k - drop_source] &&
           text[p - k - drop_source] == prompt[n - k - drop_prompt - 1])
      ++k;
    if (k >= minimum)
      elections[kind].consider({p, k + 1, q + 1}, false);
  }

  void unite(Kind dest, Kind left, Kind right) {
    auto &combined = elections[dest];
    for (auto k : {left, right})
      for (auto s : elections[k].sites)
        combined.consider(s, false);
    auto &all = combined.sites;
    std::ranges::sort(all, {}, &gap::Site::p);
    for (Id i = 1; i < all.size(); ++i)
      if (all[i].p == all[i - 1].p && all[i].d != all[i - 1].d)
        throw std::runtime_error("Duplicate support with different endings");
    auto [a, b] = std::ranges::unique(all, {}, &gap::Site::p);
    all.erase(a, b);
  }

public:
  explicit Search(Span training) : text(training) {}
  const auto &sites(Kind k) const { return elections[k].sites; }
  Record issue(Id number, Span prompt, Id w, const gap::Recent &recent) {
    Record row{};
    row.number = number;
    for (auto &e : elections)
      e.clear();
    if (!w || w >= std::min(prompt.size(), size_t(gap::longest)))
      return row;
    // gap::plan starts at argument + 2. We need at least W+1 fixed
    // positions in every case. W is positive here.
    auto work = gap::plan(recent, w - 1, prompt.size());
    Id minimum = work.lower;
    if (!minimum)
      return row;
    auto &pair = work.projection;
    row.minimum = minimum;
    row.visits = pair.cost();
    Id b = pair.near.offset + pair.near.width - 1;
    require(b < pair.far.offset, "Overlapping projections");
    for (Id origin : pair.near.positions) {
      auto at = uint64_t(origin) + pair.near.offset - 1;
      if (at >= text.size())
        continue;
      Id q = literal(prompt, at);
      if (q < b)
        continue;
      require(q <= w, "Unrecorded exact suffix");
      for (auto k : {replace, prompt_longer, source_longer})
        inspect(prompt, at, q, minimum, k);
    }
    for (Id origin : pair.far.positions) {
      auto literal_site = uint64_t(origin) + pair.far.offset - 1;
      for (auto k : {replace, prompt_longer, source_longer}) {
        auto at =
            literal_site + Id(k == source_longer) - Id(k == prompt_longer);
        if (at >= text.size())
          continue;
        Id q = literal(prompt, at);
        if (!q || q >= b)
          continue;
        require(q <= w, "Unrecorded far suffix");
        inspect(prompt, at, q, minimum, k);
      }
    }
    for (auto k : {replace, prompt_longer, source_longer}) {
      auto &v = elections[k].sites;
      std::ranges::sort(v, {}, &gap::Site::p);
      row.observations += v.size();
      for (Id j = 0; j < v.size(); ++j)
        require((!j || v[j].p > v[j - 1].p) && v[j].length > minimum &&
                    v[j].d >= 2 && v[j].length > v[j].d,
                "Invalid candidate");
    }
    unite(shift, prompt_longer, source_longer);
    unite(pooled, replace, shift);
    for (Id k = 0; k < kinds; ++k)
      row.choices[k] = voter.count(text, elections[k]);
    return row;
  }
};
} // namespace spacing
