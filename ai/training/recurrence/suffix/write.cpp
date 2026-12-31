// Control: align on the longest uninterrupted final Collection supported by
// at least three pages. Ignore the recurrence tables and all proposed Xs.
#include "../corpus.hpp"
#include <algorithm>
#include <iostream>
#include <map>
#include <set>
#include <tuple>
#include <unordered_map>

constexpr Id horizon = 6;
using Range = std::pair<Id, Id>;
using Ending = std::array<Id, horizon>;

struct EndHash {
  size_t operator()(const Ending &words) const {
    size_t h = 1;
    for (auto w : words)
      h = h * 1000003 + w;
    return h;
  }
};

struct Tally {
  Id votes = 0, first = UINT32_MAX;
  void add(Id position) {
    votes++;
    first = std::min(first, position);
  }
};

struct Winner {
  Id votes = 0, first = UINT32_MAX, tied = 0;
  template <class Table> explicit Winner(const Table &counts) {
    for (const auto &[value, t] : counts) {
      if (t.votes > votes) {
        votes = t.votes;
        first = t.first;
        tied = 1;
      } else if (t.votes == votes) {
        first = std::min(first, t.first);
        tied++;
      }
    }
  }
};

struct Answer {
  Id pages = 0;
  Range range;
  Text whole, column;
  std::vector<Winner> evidence;
};

struct Rows {
  Text text, counts, positions, page, marked;
  std::set<std::tuple<Id, Id, Id>> sorted;
  std::map<Range, Winner> next;
  Id stamp = 0;

  explicit Rows(const std::string &index)
      : text(read<Id>(index + "/text")), counts(read<Id>(index + "/counts")),
        positions(read<Id>(index + "/positions")), page(text.size()) {
    auto starts = read<Id>(index + "/starts");
    if (starts.back() != text.size() || counts.back() != positions.size())
      throw std::runtime_error("Inconsistent index");
    for (Id r = 0; r + 1 < starts.size(); r++)
      std::fill(page.begin() + starts[r], page.begin() + starts[r + 1], r);
    marked.resize(starts.size());
  }

  Line sites(Range range) const {
    auto [lo, hi] = range;
    return Line(positions.data() + lo, hi - lo);
  }

  // Pages qualify a suffix. Every occurrence inside the suffix's column
  // supplies a vote, including multiple occurrences in a single page.
  Id pages(Range range, Id stop = UINT32_MAX) {
    if (!++stamp)
      throw std::runtime_error("Too many requests");
    Id count = 0;
    for (Id pos : sites(range)) {
      Id &s = marked[page[pos]];
      if (s == stamp)
        continue;
      s = stamp;
      if (++count == stop)
        break;
    }
    return count;
  }

  std::pair<Id, Range> align(Line prefix) {
    Id w = 0;
    Range current{};
    while (w < prefix.size()) {
      Id x = prefix[prefix.size() - 1 - w];
      Range narrower;
      if (w == 0) {
        if (!x || x >= counts.size() - 1)
          break;
        narrower = {counts[x], counts[x + 1]};
      } else {
        auto [lo, hi] = current;
        auto start = positions.begin() + lo, stop = positions.begin() + hi;
        // A first token is preceded by 0, which no prompt can match.
        auto earlier = [&](Id p) { return text[p - w]; };
        // The shared index has already sorted on the last three Masses.
        // Sort each deeper subrange at most once. Later refinements only
        // reorder positions tied on all the columns already examined.
        if (w >= 3 && sorted.emplace(lo, hi, w).second)
          std::ranges::sort(start, stop, {}, earlier);
        auto hit = std::ranges::equal_range(start, stop, x, {}, earlier);
        narrower = {hit.begin() - positions.begin(),
                    hit.end() - positions.begin()};
      }
      if (narrower.second - narrower.first < 3 || pages(narrower, 3) < 3)
        break;
      current = narrower;
      ++w;
    }
    return {w, current};
  }

  Ending read_ahead(Id pos) const {
    Ending words{};
    for (auto &x : words) {
      x = text[++pos];
      if (!x)
        break;
    }
    return words;
  }

  Winner vote(Line origins, Id distance) const {
    std::unordered_map<Id, Tally> counts;
    for (Id p : origins)
      counts[text[p + distance]].add(p);
    return Winner(counts);
  }

  Winner first(Range r) {
    auto i = next.find(r);
    if (i != next.end())
      return i->second;
    auto winner = vote(sites(r), 1);
    next.emplace(r, winner);
    return winner;
  }

  Answer fixed(Range r) {
    Answer a;
    a.range = r;
    a.pages = pages(r);
    std::unordered_map<Ending, Tally, EndHash> ends;
    auto origins = sites(r);
    for (Id p : origins)
      ends[read_ahead(p)].add(p);
    auto whole = a.evidence.emplace_back(ends);
    for (auto x : read_ahead(whole.first)) {
      a.whole.push_back(x);
      if (!x)
        break;
    }
    Text live(origins.begin(), origins.end());
    for (Id d = 1; d <= horizon; d++) {
      auto selected = d == 1 ? first(r) : vote(live, d);
      a.evidence.push_back(selected);
      Id x = text[selected.first + d];
      a.column.push_back(x);
      if (!x)
        break;
      std::erase_if(live, [&](Id p) { return text[p + d] != x; });
    }
    return a;
  }
};

template <class Collection>
void field(std::ostream &stream, const Collection &values) {
  char sep = '\t';
  for (auto v : values) {
    stream << sep << v;
    sep = ' ';
  }
}

void generate(Rows &rows, std::istream &in, std::ostream &out,
              std::ostream &trace, bool fixed_only) {
  std::map<Range, Answer> cache;
  out << "row\tcut\twidth\tsites\tpages\twhole\tcolumn"
      << (fixed_only ? "\n" : "\trefresh\n");
  if (!fixed_only)
    trace << "row\tcut\twhole_votes\twhole_ties\twhole_origin\tcolumn_votes"
             "\tcolumn_ties\tcolumn_origins\trefresh_widths\trefresh_sites"
             "\trefresh_votes\trefresh_ties\trefresh_origins\n";
  Id r, q;
  while (in >> r >> q) {
    Text prompt(q);
    for (auto &w : prompt)
      if (!(in >> w) || !w)
        throw std::runtime_error("Invalid prompt");
    std::string ignored;
    std::getline(in, ignored);
    auto [width, range] = rows.align(prompt);
    if (!width) {
      out << r << '\t' << q << "\t0\t0\t0\t\t" << (fixed_only ? "\n" : "\t\n");
      if (!fixed_only)
        trace << r << '\t' << q << "\t0\t0\t0\t\t\t\t\t\t\t\t\n";
      continue;
    }
    auto it = cache.find(range);
    if (it == cache.end())
      it = cache.emplace(range, rows.fixed(range)).first;
    const auto &a = it->second;
    out << r << '\t' << q << '\t' << width << '\t'
        << a.range.second - a.range.first << '\t' << a.pages;
    field(out, a.whole);
    field(out, a.column);
    if (fixed_only) {
      out << '\n';
      continue;
    }
    auto w = a.evidence.front();
    trace << r << '\t' << q << '\t' << w.votes << '\t' << w.tied << '\t'
          << w.first;
    Text votes, ties, origins, widths, sizes, refresh;
    for (size_t j = 1; j < a.evidence.size(); j++) {
      auto choice = a.evidence[j];
      votes.push_back(choice.votes);
      ties.push_back(choice.tied);
      origins.push_back(choice.first);
    }
    field(trace, votes);
    field(trace, ties);
    field(trace, origins);
    votes.clear();
    ties.clear();
    origins.clear();
    for (Id j = 0; j < horizon; j++) {
      if (j)
        std::tie(width, range) = rows.align(prompt);
      if (!width)
        break;
      auto choice = rows.first(range);
      widths.push_back(width);
      sizes.push_back(range.second - range.first);
      votes.push_back(choice.votes);
      ties.push_back(choice.tied);
      origins.push_back(choice.first);
      Id x = rows.text[choice.first + 1];
      refresh.push_back(x);
      if (!x)
        break;
      prompt.push_back(x);
    }
    field(out, refresh);
    out << '\n';
    field(trace, widths);
    field(trace, sizes);
    field(trace, votes);
    field(trace, ties);
    field(trace, origins);
    trace << '\n';
  }
}

int main(int argc, char **argv) {
  if (argc != 4 && (argc != 5 || std::string(argv[4]) != "--all"))
    throw std::runtime_error(
        "Expected index, input requests and output prefix");
  Rows rows(argv[1]);
  std::ifstream in(argv[2]);
  std::string dest(argv[3]);
  std::ofstream out(dest + ".tsv"), trace;
  if (argc == 4)
    trace.open(dest + ".evidence");
  if (!in || !out || !trace)
    throw std::runtime_error("Cannot open files");
  generate(rows, in, out, trace, argc == 5);
  out.close();
  if (trace.is_open())
    trace.close();
  if (!in.eof() || !out || !trace)
    throw std::runtime_error("Incomplete requests or answers");
}
