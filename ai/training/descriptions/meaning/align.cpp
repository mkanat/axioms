// Align one interval in each row. A literal anchor has width one.
// Every new origin accepted here must have come from earlier articles.
#include "rows.hpp"

namespace {
using namespace roles;
struct Holder {
  std::array<std::ofstream, buckets> streams;
  uint64_t total = 0;
  Holder(const Path &dest, Id pass) {
    for (Id i = 0; i < buckets; ++i) {
      auto path = file(dest, pass, i);
      streams[i].open(path, std::ios::binary);
      require(!!streams[i], "Cannot open " + path.string());
    }
  }
  void add(Hit h) {
    Id b = Hash()(h.pair.x) % buckets;
    append(streams[b], h);
    ++total;
  }
  void finish() {
    for (auto &f : streams) {
      f.close();
      require(!!f, "Failed to flush records");
    }
  }
};

struct Option {
  Phrase phrase;
  int offset;
};
struct Site {
  Id a, b;
};
bool same(Cells seq, Id i, const Phrase &p) {
  Id n = width(p);
  return i + n <= seq.size() &&
         std::equal(p.begin(), p.begin() + n, seq.begin() + i);
}
Id locate(Cells seq, const Phrase &p) {
  Id at = none;
  for (Id i = 0; i < seq.size(); ++i)
    if (seq[i] == p[0] && same(seq, i, p)) {
      if (at != none)
        return none;
      at = i;
    }
  return at;
}
struct Align {
  Rows &rows;
  Holder &log;
  Id pass;
  Dictionary<std::vector<Phrase>> anchors;
  std::vector<Id> seen_x, seen_y;
  std::vector<Option> right, left;
  uint64_t places = 0, offered = 0, used = 0;
  Align(Rows &r, Holder &store, Id phase)
      : rows(r), log(store), pass(phase), seen_x(rows.letters.size()),
        seen_y(rows.letters.size()) {}
  void load(const Path &path, const std::set<Link> &prior) {
    for (auto &a : read<Elected>(path)) {
      auto &k = a.pair;
      if (!prior.contains(k))
        anchors[k.y].push_back(k.x);
    }
  }
  void collect(std::vector<Option> &out, Cells row,
               const std::vector<Id> &opposite, Site anchor, int extent) {
    out.clear();
    for (int direction : {-1, 1}) {
      for (int d = 1; d <= extent; ++d) {
        int start = direction < 0 ? int(anchor.a) - d : int(anchor.b) + d - 1;
        int letters = 0;
        for (int n = 0; n < int(limit); ++n) {
          int j = start + direction * n;
          if (j < 0 || j >= int(row.size()))
            break;
          Id w = row[j];
          if (!rows.letters[w] || opposite[w] == rows.n)
            break;
          letters += rows.letters[w];
          if (letters >= 2)
            out.push_back(
                {part(row, std::min(j, start), n + 1), direction * d});
        }
      }
    }
  }
  void align(Site x, Site y) {
    ++places;
    collect(right, rows.y, seen_x, y, 1);
    if (right.empty())
      return;
    collect(left, rows.x, seen_y, x, reach);
    if (left.empty())
      return;
    ++offered;
    for (auto &v : right)
      for (auto &u : left) {
        // Use the first target Mass as the anchor identity. Thus extending a
        // learned origin to the right never by itself adds independent support.
        log.add({{u.phrase, v.phrase},
                 rows.ordinal(),
                 rows.y[y.a],
                 offset(u.offset, v.offset)});
      }
  }
  void literal() {
    for (Id j = 0; j < rows.y.size(); ++j) {
      Id w = rows.y[j];
      if (rows.letters[w] < 2 || seen_x[w] != rows.n)
        continue;
      Phrase p{w, 0, 0};
      if (locate(rows.y, p) != j)
        continue;
      Id i = locate(rows.x, p);
      if (i != none)
        align({i, i + 1}, {j, j + 1});
    }
  }
  void again() {
    for (Id j = 0; j < rows.y.size(); ++j) {
      for (Id n = 1; n <= limit && j + n <= rows.y.size(); ++n) {
        if (!rows.letters[rows.y[j + n - 1]])
          break;
        auto p = part(rows.y, j, n);
        auto found = anchors.find(p);
        if (found == anchors.end() || locate(rows.y, p) != j)
          continue;
        for (auto &a : found->second) {
          if (seen_x[a[0]] != rows.n)
            continue;
          auto i = locate(rows.x, a);
          if (i != none)
            align({i, i + width(a)}, {j, j + n});
        }
      }
    }
  }
  void run() {
    while (rows.next()) {
      auto fold = group(rows.ordinal());
      if ((pass == 4 ? fold != 3 : (fold == 3 || fold + 1 < pass)) ||
          !rows.paired())
        continue;
      ++used;
      for (Id w : rows.x)
        seen_x[w] = rows.n;
      for (Id w : rows.y)
        seen_y[w] = rows.n;
      if (pass == 1 || pass == 4)
        literal();
      else
        again();
    }
    log.finish();
    std::cout << "pass " << pass << " on " << used << " articles, " << places
              << " paired origins, " << offered << " with eligible spans, "
              << log.total << " placements\n";
  }
};
} // namespace
int main(int argc, char **argv) try {
  using namespace roles;
  require(argc >= 4 && argc <= 7,
          "Need data, output folder, pass, optional anchors and exclusions");
  Path base = argv[1], out = argv[2];
  Id pass = std::stoul(argv[3]);
  require((pass == 4 && argc == 4) ||
              (pass >= 1 && pass <= 3 &&
               (argc == int(pass) + 3 || (pass == 3 && argc == 7))),
          "Invalid arguments for this pass");
  Rows rows(base);
  Holder store(out, pass);
  Align work(rows, store, pass);
  std::set<Link> prior;
  if (pass == 3)
    for (int j = 5; j < argc; ++j)
      for (auto &a : read<Elected>(argv[j]))
        prior.insert(a.pair);
  if (pass == 2 || pass == 3)
    work.load(argv[4], prior);
  work.run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
