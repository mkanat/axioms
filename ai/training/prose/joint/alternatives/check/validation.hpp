// Direct checks from the issued replies and the eligible target positions.
#pragma once
#include "units.hpp"
#include <cstring>
#include <map>
#include <optional>

namespace audit {
using prose::File;
using prose::Path;
using prose::Reply;
using prose::Span;
using prose::Text;
using Ledger = File<Record>;

// Only equality and exact prefix ranges are used. Sorting raw bytes suffices.
inline int compare(Span a, Span b) {
  if (a.data() != b.data()) {
    int cmp = std::memcmp(a.data(), b.data(),
                          std::min(a.size_bytes(), b.size_bytes()));
    if (cmp)
      return cmp;
  }
  return int(a.size() > b.size()) - int(a.size() < b.size());
}

struct Occurrence {
  Id entry, mate, start, length;
  Span key(Span text) const { return text.subspan(start, length); }
  Id end() const { return start + length; }
};

[[noreturn]] inline void fail(Id i, const char *message) {
  throw std::runtime_error("Request " + std::to_string(i) + " " + message);
}

struct Proposal {
  Reply before, after;
  Id width;
  bool replaced;
};
struct Author {
  Id page, row, end;
  Reply reply;
};

using Starts = std::map<Id, Id>; // First address plus one for each article.
struct Group {
  std::map<Id, Author> sites; // Keyed by request number plus one.
  std::map<Reply, Starts> by_reply;
  Starts pages;
  std::map<Id, Id> exclusive;

  void add(Author a) {
    Id label = a.end - a.row - 2;
    if (!sites.emplace(label, a).second)
      fail(label - 1, "is a duplicate author");
    by_reply[a.reply].try_emplace(a.page, label);
    pages.try_emplace(a.page, label);
  }
  void finish() {
    for (auto &[reply, contributions] : by_reply)
      if (contributions.size() == 1)
        ++exclusive[contributions.begin()->first];
  }
  static Id first(const Starts &x, Id page) {
    auto it = x.begin();
    if (it != x.end() && it->first == page)
      ++it;
    return it == x.end() ? 0 : it->second;
  }
  std::pair<Id, Id> count(Id page, Reply query) const {
    auto found = by_reply.find(query);
    if (found == by_reply.end())
      return {0, 0};
    auto &x = found->second;
    return {Id(x.size()) - x.contains(page), first(x, page)};
  }
  Support observe(Id label, Reply old, Reply proposed) const {
    auto &at = sites.at(label);
    Id page = at.page, self = exclusive.contains(page) ? exclusive.at(page) : 0;
    auto [before, initial] = count(page, old);
    auto [after, next] = count(page, proposed);
    return {Id(pages.size()) - 1,
            Id(by_reply.size()) - self,
            count(page, at.reply).first,
            before,
            after,
            first(pages, page),
            0,
            initial,
            next};
  }
  // If the alternative is observed, the address identifies its exact spelling.
  // A missing address and no local hit give no such identification.
  Reply identify(Id label, bool hit, Id outside) const {
    if (hit)
      return sites.at(label).reply;
    return outside ? sites.at(outside).reply : prose::abstention();
  }
};

struct Checked {
  Id n = 0, replaced = 0, zero_before = 0, zero_after = 0;
  Id early_before = 0, early_after = 0, silent_before = 0, silent_after = 0,
     end = 0;
  void write(std::ostream &out) const {
    out << '\t' << n << '\t' << replaced << '\t' << zero_before << '\t'
        << zero_after << '\t' << early_before << '\t' << early_after << '\t'
        << silent_before << '\t' << silent_after << '\t' << end;
  }
};

class Validation {
  const Text &text;
  const File<Id> &pages;
  const Ledger &full;
  File<Id> overlap;
  File<uint8_t> alphabet;
  Id h, cursor = 0;
  std::map<Id, Proposal> actual;
  std::vector<Id> candidates;

  Reply read(Span data, Id start) const {
    Reply a{};
    for (Id k = 0; k < h; ++k) {
      if (start + k >= data.size())
        throw std::out_of_range("Truncated answer");
      if (!(a[k] = data[start + k]))
        break;
    }
    return a;
  }
  Reply trim(Reply a) const {
    bool stopped = false;
    for (Id x : a) {
      if ((x == missing) != (a[0] == missing) || (stopped && x))
        throw std::runtime_error("Invalid silence or End padding");
      stopped |= !x;
    }
    return h == 1 && a[0] != missing ? Reply{a[0]} : a;
  }
  bool end(Reply a) const {
    return std::find(a.begin(), a.begin() + h, 0) != a.begin() + h;
  }
  bool alpha(Reply a) const {
    return std::ranges::all_of(Span(a).first(h), [&](Id x) {
      return x && x != missing && alphabet[x];
    });
  }
  bool clear(Id row) const {
    return !overlap[row * 2] && !overlap[row * 2 + 1];
  }

  // The sample schedule does not consult agreement with either proposal.
  void sample(prose::Source source, const Path &writers, const Ledger &whole,
              bool pilot) {
    File<prose::Written> issued(writers /
                                (source.split + (h == 1 ? ".next" : ".six")));
    File<prose::Literal> one(source.table("literal", "one"));
    File<Id> training(source.index() / "text");
    std::optional<File<prose::Written>> switches;
    if (!pilot)
      switches.emplace(
          source.table("literal", h == 1 ? "strong_next" : "strong_six"));
    Id j = 0, k = 0, row = 0, stop = 0, silent = 0, boundary = 0;
    for (Id n = 0; n < whole.size(); ++n) {
      Id i = whole[n].i;
      while (j < issued.size() && issued[j].number < i)
        ++j;
      if (j == issued.size() || issued[j].number != i)
        fail(i, "has no issued proposal");
      while (text.starts[row + 1] - row - 3 <= i)
        ++row;
      Reply candidate = trim(issued[j].proposal);
      bool take = pilot || n % 521 == 0;
      take |= end(candidate) && ++stop <= 64;
      take |= candidate[0] == missing && ++silent <= 64;
      take |= h == 1 && i + row + 4 == text.starts[row + 1] && ++boundary <= 64;
      if (!take)
        continue;
      if (switches)
        while (k < switches->size() && (*switches)[k].number < i)
          ++k;
      bool replaced =
          switches && k < switches->size() && (*switches)[k].number == i;
      auto &direct = one[i];
      Id origin = h == 1 ? direct.column : direct.whole;
      Reply prior = replaced ? trim((*switches)[k].proposal)
                    : origin ? read(training.view(), origin + 1)
                             : prose::abstention();
      if (prior == candidate)
        fail(i, "is an unchanged proposal");
      actual.emplace(i, Proposal{prior, candidate, direct.width, replaced});
    }
  }

  Id nearby(const Author &a) const {
    // Enumerate all eligible displacements. Lexicographic order breaks the tie
    // by the smaller absolute position, independent of iteration direction.
    std::pair<Id, Id> best{missing, missing};
    for (int d = -32; d <= 32; ++d) {
      int64_t other = int64_t(a.end) + d;
      if (std::abs(d) < 11 || other < text.starts[a.row] + 5 ||
          other + (h == 6 ? 6 : 0) >= text.starts[a.row + 1])
        continue;
      if (text.words[other - 1] != text.words[a.end - 1] ||
          !compare(five(other), five(a.end)))
        continue;
      best = std::min(best, std::pair{Id(std::abs(d)), Id(other)});
    }
    return best.first == missing ? 0 : best.second - a.row - 2;
  }
  Span five(Id at) const { return text.words.view().subspan(at - 5, 5); }

  void check(const Record &r, const Occurrence &o,
             const std::array<Group, 2> &g, bool last_five,
             Checked &stat) const {
    Id label = r.i + 1;
    auto &place = g[0].sites.at(label);
    auto &s = r.evidence[0];
    auto old = g[0].identify(label, r.flags & 8, s.first_before);
    auto proposed = g[0].identify(label, r.flags & 16, s.first_after);
    if (auto it = actual.find(r.i); it != actual.end()) {
      auto &submitted = it->second;
      old = submitted.before;
      proposed = submitted.after;
      if (bool(r.flags & 2) != (submitted.width < o.length) ||
          bool(r.flags & 4) !=
              (alpha(old) && alpha(proposed) && alpha(place.reply)))
        fail(r.i, "has a wrong novelty or alphabetic flag");
      ++stat.n;
      stat.replaced += submitted.replaced;
      stat.zero_before += !s.before;
      stat.zero_after += !s.after;
      stat.early_before += end(old);
      stat.early_after += end(proposed);
      stat.silent_before += old[0] == missing;
      stat.silent_after += proposed[0] == missing;
      stat.end += place.reply[0] == 0;
    }
    if (last_five) {
      auto &known = full[o.mate].evidence[0];
      if ((known.first_before &&
           g[0].sites.at(known.first_before).reply != old) ||
          (known.first_after &&
           g[0].sites.at(known.first_after).reply != proposed))
        fail(r.i, "different replies in nested claims");
    }
    if (place.end != o.end() || place.page != r.page ||
        bool(r.flags & 32) != clear(place.row) ||
        bool(r.flags & 8) != (place.reply == old) ||
        bool(r.flags & 16) != (place.reply == proposed) ||
        (old == proposed && old[0] != missing))
      fail(r.i, "has inconsistent author outcomes");
    for (Id c = 0; c < (clear(place.row) ? 2u : 1u); ++c) {
      Support required = g[c].observe(label, old, proposed);
      if (last_five && required.first)
        required.control = nearby(g[c].sites.at(required.first));
      if (required != r.evidence[c])
        fail(r.i, "has inconsistent witness articles");
    }
  }

public:
  Validation(const Text &t, const File<Id> &p, Id horizon, prose::Source source,
             const Path &writers, const Ledger &whole, bool pilot)
      : text(t), pages(p), full(whole),
        overlap(source.table("overlap", "rows")),
        alphabet(source.target() / "letters"), h(horizon) {
    prose::require((h == 1 || h == 6) && overlap.size() == 2 * text.rows(),
                   "Bad horizon or overlap rows");
    sample(source, writers, whole, pilot);
  }
  bool eligible_clear(Id row) const { return clear(row); }
  void prepare() {
    candidates.reserve(text.tokens());
    for (Id row = 0; row < text.rows(); ++row) {
      Id end = text.starts[row + 1] - 1;
      for (Id at = text.starts[row] + 5; at + (h == 6 ? 6 : 0) <= end; ++at)
        candidates.push_back(at);
    }
    std::ranges::sort(candidates, [this](Id a, Id b) {
      int relation = compare(five(a), five(b));
      return relation ? relation < 0 : a < b;
    });
  }
  void verify(std::span<const Occurrence> group, const Ledger &ledger,
              bool last_five, Checked &stat) {
    if (!last_five && std::ranges::none_of(group, [&](auto &o) {
          return actual.contains(ledger[o.entry].i);
        }))
      return;
    std::array<Group, 2> g;
    auto add = [&](Id at) {
      Id row = text.row_at(at);
      Author a{pages[row], row, at, read(text.words.view(), at)};
      g[0].add(a);
      if (clear(row))
        g[1].add(a);
    };
    if (last_five) {
      Span key = group.front().key(text.words.view());
      while (cursor < candidates.size() &&
             compare(five(candidates[cursor]), key) < 0)
        ++cursor;
      while (cursor < candidates.size() &&
             !compare(five(candidates[cursor]), key))
        add(candidates[cursor++]);
    } else {
      for (auto &o : group)
        add(o.end());
    }
    for (auto &x : g)
      x.finish();
    for (auto &o : group)
      check(ledger[o.entry], o, g, last_five, stat);
  }
};
} // namespace audit
