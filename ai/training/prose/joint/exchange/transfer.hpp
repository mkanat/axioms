// The only changing position is X in the prompt and Y in the source.
// Relabel every later Y with the *address*, not spelling, of X.
#pragma once
#include "../gap/match.hpp"
#include <optional>

namespace placement {
using namespace prose;
using gap::Decision;
using gap::Election;
using gap::Site;

inline Reply replace(Reply raw, Id mask, Id x) {
  for (Id j = 0; j < horizon; ++j)
    if (mask & (1u << j))
      raw[j] = x;
  return raw;
}

struct Placement {
  Id site, d, y, mask;
  Reply words;
  Placement(Span text, Site s)
      : site(s.p), d(s.d), y(text[site + 1 - d]), mask(0),
        words(after(text, site)) {
    for (Id j = 0; j < horizon; ++j)
      mask |= Id(words[j] == y) << j;
  }
};

struct Evidence {
  Id count = 0, differences = 0;
  void add(bool other_y, bool other_page) {
    ++count;
    differences |= Id(other_page) | (Id(other_y) << 1);
  }
  bool pages() const { return differences & 1; }
  // If these two differences occur at separate sites, those two sites
  // themselves differ in both page and Y.
  bool varied() const { return differences == 3; }
};

struct Record {
  Id number, length, n;
  Id site, d, mask, x, y, earlier, other, frequency, alternative;
  Id votes, tied;
  Evidence place, exact;
  Id raw, raw_d, raw_mask, raw_x, raw_y;

  bool accepted() const { return place.varied(); }
  Reply transferred(Span words) const {
    return replace(after(words, site), mask, x);
  }
  Reply afterwards(Span words) const {
    return replace(after(words, raw), raw_mask, raw_x);
  }
};
static_assert(sizeof(Record) == 23 * sizeof(Id));

struct Results {
  std::optional<Record> column, whole;
};

class Vote {
  // The synthetic text provides unambiguous keys for the unchanged
  // source-order elector, using IDs beyond every possible training Mass.
  static constexpr Id stride = horizon + 1;
  std::vector<Id> marked;
  std::vector<Placement> seen;
  Election voters;
  gap::Voter counter;
  Span words, offsets;
  Id marker;

  Id count(Id x) const {
    return x >= offsets.size() - 1 ? 0 : offsets[x + 1] - offsets[x];
  }
  Id closest(Span prompt, Id x, Id n) const {
    Id best = missing, other = 0;
    for (auto it = prompt.rbegin(); it != prompt.rend(); ++it) {
      Id y = *it;
      if (y == x)
        continue;
      Id k = count(y);
      Id d = std::max(n, k) - std::min(n, k);
      if (d < best) {
        best = d;
        other = y;
        if (!d)
          break;
      }
    }
    return other;
  }
  Placement original(Id p) const {
    auto it = std::ranges::lower_bound(seen, p, {}, &Placement::site);
    if (it == seen.end() || it->site != p)
      throw std::runtime_error("Original winner missing");
    return *it;
  }

  template <class Page>
  std::optional<Record> report(Id i, Span prompt, const Decision &raw,
                               const Decision &m, bool whole,
                               const Page &page) const {
    Id synthetic = whole ? m.whole : m.column;
    const auto &a = seen.at((synthetic - 1) / stride);
    if (!(whole ? a.mask : (a.mask & 1u)))
      return std::nullopt;
    Evidence place, exact;
    Id home = page(a.site);
    for (auto &b : seen) {
      if (a.d != b.d || a.mask != b.mask)
        continue;
      bool diff = a.y != b.y;
      bool external = home != page(b.site);
      place.add(diff, external);
      if (replace(a.words, a.mask, marker) == replace(b.words, b.mask, marker))
        exact.add(diff, external);
    }
    auto donor = original(whole ? raw.whole : raw.column);
    Id x = prompt[prompt.size() - a.d], n = count(x);
    Id near = closest(prompt, x, n);
    Id votes = whole ? m.votes : m.first_votes;
    if (!place.count || !exact.count || exact.count > votes ||
        (whole && exact.count != votes) || x == a.y || x == near)
      throw std::runtime_error("Invalid placement support");
    return Record{i,
                  raw.length,
                  raw.n,
                  a.site,
                  a.d,
                  a.mask,
                  x,
                  a.y,
                  prompt[prompt.size() - a.d - 1],
                  near,
                  n,
                  near ? count(near) : 0,
                  votes,
                  Id(bool(m.flags & (whole ? 1u : 4u))),
                  place,
                  exact,
                  donor.site,
                  donor.d,
                  donor.mask,
                  prompt[prompt.size() - donor.d],
                  donor.y};
  }

public:
  Vote(Span text, Span counts)
      : words(text), offsets(counts), marker(counts.size()) {
    require(counts.size() + gap::longest < missing && counts.size() > 1,
            "No space for marker addresses");
  }

  template <class Page>
  Results decide(Id i, Span prefix, const Decision &raw, Election &sites,
                 const Page &page) {
    if (sites.sites.size() != raw.n || !raw.n)
      throw std::runtime_error("Missing observed sites");
    if (raw.n == 1 && !Placement(words, sites.sites.front()).mask)
      return {};
    std::ranges::sort(sites.sites, {}, &Site::p);
    if (raw.n > 1) {
      auto checked = counter.count(words, sites);
      if (checked.length != raw.length || checked.n != raw.n ||
          checked.d != raw.d || checked.column != raw.column ||
          checked.whole != raw.whole || checked.votes != raw.votes ||
          checked.first_votes != raw.first_votes || checked.flags != raw.flags)
        throw std::runtime_error("Original ballot differs");
    }
    voters.clear();
    marked.clear();
    marked.push_back(0);
    seen.clear();
    Id previous = 0;
    bool has_mark = false;
    for (auto s : sites.sites) {
      if (s.p <= previous || s.length != raw.length || s.d < 2 ||
          s.d >= raw.length || s.d >= gap::longest)
        throw std::runtime_error("Invalid training placement");
      previous = s.p;
      const auto &a = seen.emplace_back(words, s);
      has_mark |= bool(a.mask);
      voters.sites.push_back({Id(marked.size()), raw.length, a.d});
      marked.push_back(0);
      auto key = replace(a.words, a.mask, marker + a.d);
      marked.insert(marked.end(), key.begin(), key.end());
    }
    if (!has_mark)
      return {};
    auto decisions = counter.count(marked, voters);
    return {report(i, prefix, raw, decisions, false, page),
            report(i, prefix, raw, decisions, true, page)};
  }
};
} // namespace placement
