// Outcome tables only. This file is deliberately isolated from all searches.
#pragma once
#include "proposal.hpp"
#include <charconv>
#include <map>
#include <unordered_map>

namespace references {
using namespace shorter;

struct Link {
  Id start{}, end{}, key{};
  Id width() const { return end - start; }
  Span display(Span text) const { return text.subspan(start, width()); }
  explicit operator bool() const { return key != 0; }
};
using Links = std::vector<Link>;
inline Link at(const Links &line, int64_t position) {
  for (auto a : line)
    if (a.start >= position)
      return a.start == position ? a : Link{};
  return {};
}

inline Id column(const char *&p, const char *end) {
  Id x;
  auto parsed = std::from_chars(p, end, x);
  if (parsed.ec != std::errc{} || parsed.ptr == end || *parsed.ptr != '\t')
    throw std::runtime_error("Malformed link");
  p = parsed.ptr + 1;
  return x;
}

// Indexed left-to-right intervals from the original link extractor. A pilot
// uses the same row numbering and a smaller number of complete articles.
struct Labels {
  File<char> bytes;
  File<Wide> offsets;
  const Text &text;
  Labels(Path file, const Text &t)
      : bytes(file.string() + ".links.tsv"),
        offsets(file.string() + ".links.idx"), text(t) {
    require(offsets.size() > t.rows() && !offsets[0] &&
                offsets[offsets.size() - 1] == bytes.size(),
            "Incorrect annotation lengths");
  }
  template <class F> void each(Id row, F action) const {
    auto a = offsets[row], b = offsets[row + 1];
    if (a == b)
      return;
    require(a < b && b <= bytes.size(), "Incorrect link offsets");
    auto p = &bytes[a], end = p + (b - a);
    Id start = text.starts[row], last = start;
    while (p != end) {
      Id r = column(p, end);
      Link link{column(p, end) + start, column(p, end) + start, column(p, end)};
      if (r != row || !link || last > link.start || link.start >= link.end ||
          link.end >= text.starts[row + 1])
        throw std::runtime_error("Bad or overlapping display");
      last = link.end;
      action(link);
      p = std::find(p, end, '\n');
      if (p == end)
        throw std::runtime_error("Truncated link");
      ++p;
    }
  }
  Links read(Id r) const {
    Links v;
    each(r, [&](Link a) { v.push_back(a); });
    return v;
  }
};

struct Titles {
  File<char> bytes;
  File<Wide> offsets;
  explicit Titles(Path file)
      : bytes(file.string() + ".tsv"), offsets(file.string() + ".idx") {}
  bool exact(Id key) const {
    auto p = &bytes[offsets[key - 1]];
    auto end = p + (offsets[key] - offsets[key - 1]);
    require(column(p, end) == key && p < end, "Invalid destination");
    return *p != '-';
  }
};

struct Hash {
  size_t operator()(Span a) const {
    size_t r = 0;
    for (auto x : a)
      r = r * 1000003 + x;
    return r;
  }
};
struct Equal {
  bool operator()(Span a, Span b) const { return std::ranges::equal(a, b); }
};
template <class T> using Displays = std::unordered_map<Span, T, Hash, Equal>;

// Use the most recent observed label strictly before the first X only if
// there is no label directly on X. Never project it onto the answer.
struct EarlierLinks {
  Id page = missing;
  Displays<Links> within;
  void observe(Id article, Span text, const Links &line) {
    if (page != article) {
      page = article;
      within.clear();
    }
    for (auto a : line)
      within[a.display(text)].push_back(a);
  }
  Link previous(Id start, Span x) const {
    auto i = within.find(x);
    if (i != within.end())
      for (auto j = i->second.rbegin(); j != i->second.rend(); ++j)
        if (j->end <= start)
          return *j;
    return {};
  }
};

enum Group : Id {
  raw_group = 1,
  supported_group = 2,
  added_group = 4,
  confirm_group = 8,
  proposal_group = 16,
  combined_group = 32,
  declined_group = 64
};
constexpr std::array group{"unrestricted", "support",  "added",
                           "confirmation", "proposal", "combined",
                           "declined"};
template <class F> void groups(Id mask, F f) {
  for (Id k = 0; k < group.size(); ++k)
    if ((mask >> k) & 1)
      f(std::string(group[k]));
}

struct Query {
  Pair d;
  Id mask, row, page, source_row, source_page, literal_row, literal;
  Id source_first, source_end;
  bool clear;
  Id cut() const { return d.number + row + 3; }
};

struct First {
  Id row = missing;
  std::vector<Id> seen;
  bool take(Id r, Id start) {
    if (row != r) {
      require(row == missing || r > row, "Questions out of order");
      row = r;
      seen.clear();
    }
    if (std::ranges::find(seen, start) != seen.end())
      return false;
    seen.push_back(start);
    return true;
  }
};

struct Pairs {
  Id n = 0, own = 0, other = 0, gain = 0, loss = 0, up = 0, down = 0;
  Id last = missing;
  int balance = 0;
  void close() {
    up += balance > 0;
    down += balance < 0;
    balance = 0;
  }
  void add(Id page, bool yes, bool control) {
    if (page != last) {
      close();
      last = page;
    }
    ++n;
    own += yes;
    other += control;
    gain += yes && !control;
    loss += !yes && control;
    balance += int(yes) - int(control);
  }
  void write(std::ostream &out) {
    close();
    require(gain + other == own + loss, "Bad pair counts");
    for (auto v : {n, own, other, gain, loss, up, down})
      out << '\t' << v;
  }
};

// For an equal displayed Mass, keep one destination per training article.
// Excluding the current donor can make a former runner-up the majority.
struct Display {
  Id n = 0, last = missing, first = 0, first_page = missing, second = 0;
  std::unordered_map<Id, Id> exclude, totals;
  Id best = 0, count = 0, next = 0;
  void add(Id page, Id key) {
    if (last == page)
      return;
    if (last != missing && last > page)
      throw std::runtime_error("Incorrect article order");
    last = page;
    ++totals[key];
    if (!n) {
      first = key;
      first_page = page;
    } else if (n == 1)
      second = key;
    ++n;
    if (auto p = exclude.find(page); p != exclude.end())
      p->second = key;
  }
  void finish() {
    for (auto [key, occurrences] : totals)
      if (occurrences > count) {
        next = count;
        count = occurrences;
        best = key;
      } else
        next = std::max(next, occurrences);
  }
  struct Outside {
    Id pages;
    bool varied, first, has_majority, majority;
  };
  Outside outside(Id source, Id key) const {
    Id remove = exclude.at(source);
    require(remove && n, "Missing source link");
    Id choices = totals.size() - (totals.at(remove) == 1);
    Id high = std::max(next, count - (remove == best));
    Id matches = totals.contains(key) ? totals.at(key) - (key == remove) : 0;
    require(matches <= high && high < n, "Inconsistent modal count");
    return {n - 1, choices >= 2, (source == first_page ? second : first) == key,
            2 * high > n - 1, 2 * matches > n - 1};
  }
};
} // namespace references
