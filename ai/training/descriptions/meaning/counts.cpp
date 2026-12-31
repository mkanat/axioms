// Independent article totals. Count the two strings in their respective
// rows at any possible displacement, including zero matches to an origin.
#include "elect.hpp"

namespace {
using namespace roles;
struct List {
  Id begin = none, end = 0;
};
struct Index {
  Dictionary<Id> ids;
  std::vector<uint8_t> mask;
  std::vector<Id> marks, totals, here;
  explicit Index(size_t n) : mask(n) {}
  Id add(const Phrase &w) {
    auto [it, fresh] = ids.try_emplace(w, ids.size());
    if (fresh) {
      marks.push_back(0);
      totals.push_back(0);
      mask.at(w[0]) |= 1u << width(w);
    }
    return it->second;
  }
  void gather(Cells seq, Id stamp) {
    here.clear();
    for (Id p = 0; p < seq.size(); ++p) {
      auto m = mask[seq[p]];
      for (Id n = 1; m && n <= limit && p + n <= seq.size(); ++n)
        if (m & (1u << n)) {
          auto it = ids.find(part(seq, p, n));
          if (it != ids.end() && marks[it->second] != stamp) {
            marks[it->second] = stamp;
            ++totals[it->second];
            here.push_back(it->second);
          }
        }
    }
  }
};
struct Point {
  Id x, y;
};
inline uint64_t cell(Id a, Id b) { return (uint64_t(a) << 32) | b; }
struct Tally {
  Index xs, ys;
  std::vector<Id> both;
  std::vector<Point> points;
  std::vector<List> ranges;
  std::unordered_map<uint64_t, Id> large;
  static constexpr Id small = 16;
  Tally(size_t n, const Path &path) : xs(n), ys(n) {
    auto stats = read<Summary>(path);
    points.reserve(stats.size());
    for (auto &s : stats) {
      auto &p = s.record.pair;
      Id x = xs.add(p.x), y = ys.add(p.y);
      if (x == ranges.size())
        ranges.emplace_back();
      auto &l = ranges[x];
      if (l.begin == none)
        l.begin = points.size();
      if (points.size() != l.end && points.size() != l.begin)
        throw std::runtime_error("Unsorted summaries");
      points.push_back({x, y});
      l.end = points.size();
    }
    both.resize(points.size());
    for (auto &r : ranges)
      if (r.end - r.begin > small)
        for (Id i = r.begin; i < r.end; ++i) {
          auto [x, y] = points[i];
          large.emplace(cell(x, y), i);
        }
  }
  void visit(const Rows &r) {
    xs.gather(r.x, r.n);
    ys.gather(r.y, r.n);
    for (Id x : xs.here) {
      auto l = ranges[x];
      if (l.end - l.begin <= small) {
        for (Id i = l.begin; i < l.end; ++i)
          both[i] += ys.marks[points[i].y] == r.n;
      } else {
        for (Id y : ys.here) {
          auto key = cell(x, y);
          auto it = large.find(key);
          if (it != large.end())
            ++both[it->second];
        }
      }
    }
  }
  void write(Path dest) {
    std::ofstream out(dest, std::ios::binary);
    for (Id i = 0; i < points.size(); ++i) {
      auto [x, y] = points[i];
      append(out, Exposure{xs.totals[x], ys.totals[y], both[i]});
    }
    out.close();
    require(!!out, "Cannot write counts");
    std::cout << points.size() << " pairs, " << ranges.size() << " prose and "
              << ys.ids.size() << " description intervals\n";
  }
};
} // namespace
int main(int argc, char **argv) try {
  using namespace roles;
  require(argc == 6,
          "Need source directory, summaries, lower and upper fold, output");
  Rows rows(argv[1]);
  Tally counts(rows.letters.size(), argv[2]);
  Id lo = std::stoul(argv[3]), hi = std::stoul(argv[4]);
  require(lo <= hi && hi <= 3, "Invalid article range");
  while (rows.next())
    if (group(rows.ordinal()) >= lo && group(rows.ordinal()) <= hi &&
        rows.paired())
      counts.visit(rows);
  counts.write(argv[5]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
