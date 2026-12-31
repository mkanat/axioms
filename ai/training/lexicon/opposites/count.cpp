// Align the short utterance alternatives on independently discovered signs.
#include "rules.hpp"
#include <cstdint>
#include <sstream>

struct Counter {
  Id n = 0, books = 0, last = UINT32_MAX;
  void see(Id book) {
    ++n;
    if (last != book) {
      ++books;
      last = book;
    }
  }
};
constexpr Id groups = 8;
enum Index : Id {
  Joint,
  Punct,
  Tight,
  First,
  Second,
  Prefix,
  Suffix,
  Dense,
  All,
  Distance,
  Inside,
  Left,
  After,
  Alphabetic,
  Before,
  Back,
  Size
};
constexpr std::array<const char *, Size> fields{
    "joint",  "punct",      "tight",  "first",    "second", "prefix",
    "suffix", "dense",      "all",    "distance", "inside", "left",
    "after",  "alphabetic", "before", "back"};

struct Result {
  Id pair = 0, distinct = 0, reversed = 0, repeated = 0;
  Id initial = 0;
  std::array<Counter, Size> counts;
};

struct Orientation {
  Id direction = 0, book = 0;
  void add(Result &r, const Interval &e) {
    const Id this_way = e.tag & 8U ? 1 : 2;
    if (!direction) {
      ++r.distinct;
      book = e.book;
    }
    if (book != UINT32_MAX && book != e.book) {
      ++r.repeated;
      book = UINT32_MAX;
    }
    if (direction && !(direction & this_way))
      ++r.reversed;
    direction |= this_way;
  }
};

struct Aligned {
  std::vector<Result> totals;
  std::vector<Id> slots;
  std::vector<char> alphabetic;
  std::unordered_map<std::uint64_t, Orientation> midpoints;
  std::unordered_map<Gap, std::vector<Rule>, Mix> matches;
  std::unordered_map<std::uint64_t, std::vector<Rule>> lefts;
  std::array<bool, radius + 1> distances{};

  static std::uint64_t join(Id a, Id b) { return std::uint64_t(a) << 32 | b; }

  explicit Aligned(const std::string &root) {
    totals.emplace_back();
    std::ifstream input(root + "/occupants");
    std::string line;
    while (std::getline(input, line)) {
      std::istringstream row(line);
      Id pair;
      if (!(row >> pair) || !pair || pair <= totals.back().pair)
        throw std::runtime_error("Unordered pair IDs");
      slots.resize(pair + 1);
      slots[pair] = totals.size();
      totals.emplace_back().pair = pair;
    }
    if (!input.eof() || slots.empty())
      throw std::runtime_error("No candidates");
    std::ifstream f(root + "/alpha", std::ios::binary | std::ios::ate);
    if (!f || f.tellg() <= 0)
      throw std::runtime_error("Missing letter evidence");
    alphabetic.resize(f.tellg());
    if (!f.seekg(0).read(alphabetic.data(), alphabetic.size()))
      throw std::runtime_error("Truncated letter evidence");

    for (auto r : rules(root + "/rules")) {
      matches[r.gap].push_back(r);
      if (r.mask & 1U) {
        if (!r.earlier)
          throw std::runtime_error("No earlier origin");
        distances[r.between + 1] = true;
        lefts[join(r.between + 1, r.left)].push_back(r);
      }
    }
  }

  void observe(const Interval &e, std::ostream &evidence) {
    Id pair = e.tag >> 4;
    if (pair >= slots.size() || !slots[pair])
      return;
    Result &r = totals[slots[pair]];
    const Id d = e.tag & 7U;
    if (!d || d > radius)
      throw std::runtime_error("Invalid distance");
    auto &counts = r.counts;
    counts[All].see(e.book);
    if (d == 2 && alphabetic.at(e.between[0])) {
      counts[Alphabetic].see(e.book);
      midpoints[join(pair, e.between[0])].add(r, e);
    }
    if (distances[d]) {
      counts[Distance].see(e.book);
      const auto it = lefts.find(join(d, e.left));
      if (it != lefts.end())
        for (const auto &s : it->second)
          if (s.admits(e.left, e.further_left)) {
            counts[Left].see(e.book);
            break;
          }
    }
    Gap gap;
    std::copy_n(e.between, gap.size(), gap.begin());
    auto it = matches.find(gap);
    if (it == matches.end())
      return;

    Id flags = 0;
    bool inside = false, after = false;
    for (const auto &s : it->second) {
      if (s.mask & 1U) {
        inside = true;
        after |= s.admits(e.right, e.further_right);
      }
      if (!s.admits(e.left, e.further_left))
        continue;
      flags |= s.mask;
      if (s.mask & 1U)
        store(evidence, std::array{e.tag, e.book, e.position, s.id});
    }
    if (inside)
      counts[Inside].see(e.book);
    if (after)
      counts[After].see(e.book);
    if (flags & 1U) {
      counts[e.tag & 8U ? Back : Before].see(e.book);
      if (!r.initial)
        r.initial = e.position;
    }
    for (Id i = 0; i < groups; ++i)
      if ((flags >> i) & 1U)
        counts[i].see(e.book);
  }

  void report(const std::string &path) const {
    std::ofstream out(path);
    out << "pair distinct reversed repeated initial";
    for (const auto &label : fields)
      out << ' ' << label << ' ' << label << "_books";
    out << '\n';
    for (const auto &v : totals) {
      if (!v.pair)
        continue;
      out << v.pair << ' ' << v.distinct << ' ' << v.reversed << ' '
          << v.repeated << ' ' << v.initial;
      for (const auto &x : v.counts)
        out << ' ' << x.n << ' ' << x.books;
      out << '\n';
    }
    out.close();
    if (!out)
      throw std::runtime_error("Incomplete count table");
  }
};

int main(int argc, char **argv) {
  if (argc != 2)
    throw std::runtime_error("Expected work directory");
  std::string root = argv[1];
  Aligned table(root);
  std::ifstream in(root + "/intervals", std::ios::binary);
  std::ofstream out(root + "/aligned", std::ios::binary);
  Interval rec;
  while (in.read(reinterpret_cast<char *>(&rec), sizeof rec))
    table.observe(rec, out);
  out.close();
  if (!in.eof() || in.gcount() || !out)
    throw std::runtime_error("Incomplete input or output");
  table.report(root + "/counts");
}
