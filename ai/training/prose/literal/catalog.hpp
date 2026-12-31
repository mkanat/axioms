// Common endings and their exact votes. No prompt, outcome or held-out
// vocabulary participates in making this index.
#pragma once
#include "ties.hpp"

namespace literal::live {
using check::Bin;
using check::Words;
using ties::Alternative;
constexpr Id version = 1;

struct Info {
  Id format, minimum, text, vocabulary, sites, articles, entries, sorted;
};

struct Entry {
  Id word = 0, first_child = 0, children = 0, begin = 0, ends = 0;
  Reply choice{};
  check::Tie order{};
  Alternative shorter{};
};
static_assert(sizeof(Entry) == 18 * sizeof(Id));

// From each ending, the children add one earlier Mass. All sites are in
// order by that Mass. The ordinary index already has this property for
// widths one and two. A separate array supplies it for prevalent triples
// and their longer descendants. Descendants reuse the same physical sites.
struct Layout {
  const Training &train;
  std::span<const Entry> entries;
  View sorted;
  Id minimum;

  Id next(Id node, Id word) const {
    const auto &x = entries[node];
    auto range = entries.subspan(x.first_child, x.children);
    auto p = std::ranges::lower_bound(range, word, {}, &Entry::word);
    return p == range.end() || p->word != word
               ? 0
               : Id(p - range.begin()) + x.first_child;
  }

  View sites(Id node) const {
    const auto &x = entries[node];
    auto source = x.choice.width < 3 ? train.positions : sorted;
    return source.subspan(x.begin, x.choice.sites);
  }

  View rest(Id parent, Id word) const {
    View out;
    if (!parent)
      out = train.occurrences(word);
    else {
      Id width = entries[parent].choice.width;
      out = View(std::ranges::equal_range(sites(parent), word, {}, [&](Id p) {
        return train.text[p - width];
      }));
    }
    if (out.size() >= minimum)
      throw std::runtime_error("Missing common ending");
    return out;
  }

  // Move the origin to the end of a proposed continuation. Its earlier
  // columns now describe both that reply and the shorter left alignments.
  // An earlier End uses a separate count at the final real spelling.
  std::vector<Id> support(Id origin, Id width, bool column) const {
    View text = train.text;
    Id end = origin;
    bool terminal = false;
    for (Id i = 0; i < (column ? 1u : horizon); ++i) {
      if (!text[end + 1]) {
        terminal = true;
        break;
      }
      ++end;
    }
    Id extra = end - origin, largest = width - 1 + extra;
    std::vector<Id> result(width - 1);
    Id parent = 0;
    for (Id d = 1; d <= largest; ++d) {
      Id word = text[end + 1 - d], child = next(parent, word);
      if (child) {
        parent = child;
        if (d > extra)
          result[largest - d] =
              terminal ? entries[child].ends : entries[child].choice.sites;
        continue;
      }
      std::vector<Id> lengths(largest + 1);
      for (Id p : rest(parent, word)) {
        if (terminal && text[p + 1])
          continue;
        Id k = d;
        while (k < largest && text[p - k] == text[end - k])
          ++k;
        ++lengths[k];
      }
      Id n = 0;
      for (Id k = largest; k >= d && k > extra; --k) {
        n += lengths[k];
        result[largest - k] = n;
      }
      break;
    }
    if (result.empty() || !result.front())
      throw std::runtime_error("Proposed answer lost its occurrence");
    return result;
  }

  Alternative ties_at(View posts, const Reply &c) const {
    Alternative out{c.whole, c.column, c.whole};
    if (c.width < 2 || !(c.flags & 5))
      return out;
    auto text = train.text;
    std::unordered_map<Id, Bin> first;
    std::unordered_map<Words, Bin, ties::Spelling> whole;
    for (Id p : posts) {
      first[text[p + 1]].put(p);
      if (c.flags & 1) {
        Words answer{};
        Id q = p;
        for (auto &x : answer)
          if (!(x = text[++q]))
            break;
        whole[answer].put(p);
      }
    }
    if (c.flags & 4) {
      std::vector<Id> top;
      for (const auto &[word, b] : first) {
        if (b.n != c.first_votes)
          continue;
        auto order = support(b.first, c.width, true);
        if (order > top || (order == top && b.first < out.column)) {
          out.column = b.first;
          top = std::move(order);
        }
      }
      out.column = ties::finish(text, posts, c, out.column);
    }
    if (c.flags & 1) {
      std::vector<Id> top, second;
      Id leading = 0;
      for (const auto &[words, b] : whole) {
        if (b.n != c.votes)
          continue;
        auto order = support(b.first, c.width, false);
        if (order > top || (order == top && b.first < out.whole)) {
          out.whole = b.first;
          top = order;
        }
        Id n = first.at(words[0]).n;
        if (n > leading ||
            (n == leading && (order > second || (order == second &&
                                                 b.first < out.whole_first)))) {
          leading = n;
          out.whole_first = b.first;
          second = std::move(order);
        }
      }
    }
    return out;
  }
};

struct Catalog {
  Map<Info> info;
  Map<Entry> entries;
  Map<Id> positions;
  Layout table;
  static Id checked(const Map<Info> &info, const Training &train, size_t n,
                    size_t m) {
    if (info.n != 1)
      throw std::runtime_error("Missing index metadata");
    auto &r = info.base[0];
    if (r.format != version || !r.minimum || r.text != train.text.size() ||
        r.vocabulary != train.counts.size() - 1 ||
        r.sites != train.positions.size() ||
        r.articles + 1 != train.pages.begin.size() || r.entries != n ||
        r.sorted != m || !n)
      throw std::runtime_error("Different training index or incomplete cache");
    return r.minimum;
  }
  Catalog(const Path &dir, const Training &train)
      : info(dir / "info"), entries(dir / "entries"), positions(dir / "sites"),
        table{train, entries.data(), positions.data(),
              checked(info, train, entries.n, positions.n)} {
    if (entries.base[0].word || entries.base[0].choice.width ||
        entries.base[0].first_child != 1)
      throw std::runtime_error("Invalid root entry");
  }
};
} // namespace literal::live
