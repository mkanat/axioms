// Necessary conditions for the writer to produce an actual fresh six.
// This header is used during evaluation only, never to choose an answer.
#pragma once
#include "donor.hpp"
#include "outcomes.hpp"

namespace audit {

constexpr Id narrower = 1u, equal = 2u, wider = 4u;
inline Id relation(Id v, Id w) {
  return v < w ? narrower : v == w ? equal : wider;
}
constexpr Id placement(Id h, Id w) { return 1u << (5 * h + w - 1); }
constexpr Id rare_limit = 1500000;

struct Allowed {
  const Table<std::uint8_t> &letters;
  Table<Id> starts;
  Allowed(const Paths &p, const Input &input)
      : letters(input.letters), starts(p.training() / "counts") {}
  bool operator()(Words s) const {
    if (!letters[s.front()] || !letters[s.back()])
      return false;
    bool enough = false;
    for (auto x : s) {
      if (!x)
        return false;
      enough |= letters[x] && (x >= starts.size() - 1 ||
                               starts[x + 1] - starts[x] < rare_limit);
    }
    return enough;
  }
};

// Store the physical position of the end of a triple from C D or B.
// The selected posting list can be shorter than that of C alone.
struct Anchor {
  Words sites;
  Id offset;
  bool right;
};

class Passage {
  struct Record {
    std::array<Id, 3> key{};
    Words sites;
  };
  Training training;
  const Allowed &allowed;
  std::vector<Record> recent;
  Words list(Words s) {
    auto &slot = recent[(s[0] * 2654435761u ^ s[1] * 1000003u ^ s[2]) >> 14];
    if (!std::ranges::equal(s, slot.key)) {
      std::ranges::copy(s, slot.key.begin());
      slot.sites = training.endings(s);
    }
    return slot.sites;
  }
  Anchor choose(Words d, Words b) {
    Anchor anchor{list(d.last(3)), Id(d.size() - 1), false};
    for (bool right : {false, true}) {
      auto part = right ? b : d;
      for (Id i = 2; i < part.size() && anchor.sites.size() > 32; ++i) {
        auto sites = list(part.subspan(i - 2, 3));
        if (sites.size() < anchor.sites.size())
          anchor = {sites, i, right};
      }
    }
    return anchor;
  }
  bool match(size_t i, Words s) const {
    auto t = training.text();
    return i + s.size() <= t.size() &&
           (s.empty() || !std::memcmp(t.data() + i, s.data(), s.size_bytes()));
  }

public:
  Wide queries = 0, probes = 0, checks = 0;
  Passage(const Paths &p, const Allowed &a)
      : training(p), allowed(a), recent(1u << 18) {}

  // Prefix d includes C. The Y to be matched has width v.
  void search(Words d, Words b, Id w, Id &seen) {
    Id possible = equal | (w > 1 ? narrower : 0) | (w < 5 ? wider : 0);
    if (!(possible & ~seen))
      return;
    ++queries;
    auto anchor = choose(d, b);
    Words t = training.text();
    for (Id p : anchor.sites) {
      ++probes;
      if (p < anchor.offset + 2)
        continue;
      size_t selected = p - anchor.offset;
      if (!match(selected, anchor.right ? b : d))
        continue;
      for (Id v = 1; v <= 5; ++v) {
        Id mask = relation(v, w);
        if (seen & mask)
          continue;
        if (anchor.right && selected < d.size() + v + 2)
          continue;
        size_t start = anchor.right ? selected - v - d.size() : selected;
        size_t gap = start + d.size();
        if (gap + v > t.size())
          continue;
        if (anchor.right ? !match(start, d) : !match(gap + v, b))
          continue;
        ++checks;
        auto y = t.subspan(gap, v);
        if (!allowed(y) || !prior_occurrence(t, Id(start + 2), y))
          continue;
        seen |= mask;
        if (!(possible & ~seen))
          return;
      }
    }
  }
};

struct Screen {
  bool known = false, cover = false, separate = false, attached = false;
  Id returns = 0, slot = 0;
  bool restricted() const { return returns || slot; }
  bool checked = false;
  Id flank = 0, edge = 0;
  Id repeated() const { return flank | edge; }
  Id supported() const { return repeated() | (slot ? equal : 0u); }

  void report(std::ostream &out, const Open &q, bool hit) const {
    out << q.n << '\t' << hit << '\t' << known << '\t' << cover << '\t'
        << separate << '\t' << attached << '\t' << returns << '\t' << slot
        << '\t' << checked << '\t' << flank << '\t' << edge << '\n';
  }

  // If the end of X is hidden by the horizon, a longer prior Collection can
  // qualify. Keep all widths of those full Xs for the displacement test.
  void occurrences(const Allowed &a, Words prior, Words x, Id h) {
    Id limit = h + x.size() == 6 ? 5 : x.size();
    for (size_t i = 0; i + x.size() <= prior.size(); ++i) {
      if (prior[i] != x[0] ||
          std::memcmp(prior.data() + i, x.data(), x.size_bytes()))
        continue;
      for (Id w = x.size(); w <= limit && i + w <= prior.size(); ++w) {
        if (a(prior.subspan(i, w)))
          returns |= placement(h, w);
      }
    }
  }
  void check_slot(const Supplied &article, const Input &input, const Open &q,
                  Id h) {
    auto middle = q.truth[h];
    if (!input.letters[middle] ||
        !article.contains(input.text.view().subspan(q.p + h, 3)) ||
        article.initial(middle))
      return;
    auto &origins = input.one_record[q.n];
    auto d = after(input.train.view(), origins[5]);
    if (d == blank || !d[5] || !input.letters[d[h]] ||
        article.contains(Words(d).subspan(h, 1)))
      return;
    if (d != after(input.train.view(), origins[3]))
      return;
    d[h] = middle;
    if (d == q.truth)
      slot |= 1u << h;
  }
  Screen(const Open &q, const Facts &f, const Supplied &article,
         const Allowed &a) {
    Id offset = q.p - f.i;
    Range projected(f.prior, offset);
    auto count = pieces(projected.any.widths);
    known = count > 0;
    cover = known && count <= 3;
    if (!cover)
      return;
    auto text = f.data.text.view();
    auto width = [&](Id j) { return f.data.one_record[q.n + j][0]; };
    for (Id h = 0; h < 6; ++h) {
      if (width(h) < h)
        continue;
      for (Id k = 1; k <= 5 && h + k <= 6; ++k) {
        if (width(6) < 6 - h - k)
          continue;
        auto seen = f.prior.get(offset, h + k);
        if (seen.e < k && seen.p < k)
          continue;
        separate = true;
        if (offset < 2 || width(h) < 3 + h)
          continue;
        attached = true;
        Id x = q.truth[h];
        if (!f.data.letters[x])
          continue;
        if (k == 1 && h < 5)
          check_slot(article, f.data, q, h);
        if (offset > 2)
          occurrences(a, text.subspan(f.i, offset - 2),
                      Words(q.truth).subspan(h, k), h);
      }
    }
  }
  void verify(Passage &search, Words text, const Open &q) {
    checked = true;
    Id remaining = returns;
    while (remaining) {
      auto i = std::countr_zero(remaining);
      Id h = i / 5, w = i % 5 + 1;
      Words d = text.subspan(q.p - 2, 3 + h);
      Words b = Words(q.truth).subspan(std::min(6u, h + w));
      search.search(d, b, w, b.empty() ? edge : flank);
      remaining &= remaining - 1;
    }
  }
};

} // namespace audit
