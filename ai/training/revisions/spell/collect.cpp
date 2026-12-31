// Collect changed intervals with two observed positions on each side.
// All input here is training. No evaluation or preset spelling list is needed.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <string>
#include <string_view>
#include <tuple>
#include <unordered_map>
#include <vector>

namespace {
using Path = std::filesystem::path;
using Word = std::string_view;
using Row = std::vector<Word>;
using Id = uint32_t;
using Count = uint64_t;
using Stream = std::ofstream;
static_assert(std::endian::native == std::endian::little);

void require(bool b, const char *message) {
  if (!b)
    throw std::runtime_error(message);
}

Stream writer(const Path &path) {
  Stream out(path);
  out.exceptions(std::ios::failbit | std::ios::badbit);
  return out;
}

Word field(Word &line) {
  auto t = line.find('\t');
  require(t != 0 && t != Word::npos, "Need six columns");
  Word out = line.substr(0, t);
  line.remove_prefix(t + 1);
  return out;
}

// Both keyed tables use byte-ordered UTF-8 keys. Offsets include the
// exclusive end. The last count per row permits cheap frequency checks.
class Table {
  Stream lines, offsets, counts;
  Count offset = 0;
  void write() {
    offsets.write(reinterpret_cast<const char *>(&offset), sizeof(offset));
  }

public:
  Table(const Path &folder, const std::string &name)
      : lines(writer(folder / (name + ".tsv"))),
        offsets(writer(folder / (name + ".idx"))),
        counts(writer(folder / (name + ".n"))) {
    write();
  }
  void add(const std::string &head, Count n) {
    require(n <= UINT32_MAX, "Too many observations");
    Id count = n;
    counts.write(reinterpret_cast<const char *>(&count), sizeof(count));
    std::string line = head + '\t' + std::to_string(n) + '\n';
    lines << line;
    offset += line.size();
    write();
  }
  void close() {
    lines.close();
    offsets.close();
    counts.close();
  }
};

void literal(const Path &folder, Count n, const std::string &name) {
  // Give each article one vote in the specified columns. X is the whole
  // earlier spelling. L and R are literal neighbors in the earlier row.
  std::ifstream input(folder / "intervals.tsv");
  require(bool(input), "Missing intervals");
  input.exceptions(std::ios::badbit);
  std::vector<std::pair<std::string, std::string>> records;
  records.reserve(n);
  std::string line;
  while (std::getline(input, line)) {
    Word in(line);
    Word page = field(in);
    field(in);
    field(in);
    field(in);
    // The left neighbor may be Start.
    auto k = in.find('\t');
    require(k != Word::npos, "Invalid left neighbor");
    Word left = in.substr(0, k);
    in.remove_prefix(k + 1);
    Word x = field(in), y = field(in);
    std::string key;
    if (name == "literal" || name.find('X') != std::string::npos) {
      key += x;
      key += '\t';
    }
    if (name.find('L') != std::string::npos) {
      key += left;
      key += '\t';
    }
    if (name.find('R') != std::string::npos) {
      key += in;
      key += '\t';
    }
    key += y;
    records.emplace_back(std::move(key), std::string(page));
  }
  require(records.size() == n, "Missing interval");
  std::sort(records.begin(), records.end());
  Table out(folder, name);
  for (size_t i = 0; i < n;) {
    size_t j = i + 1;
    Count count = 1;
    while (j < n && records[j].first == records[i].first) {
      count += records[j].second != records[j - 1].second;
      ++j;
    }
    out.add(records[i].first, count);
    i = j;
  }
  out.close();
}

Row split(Word line) {
  Row out;
  while (!line.empty()) {
    auto i = line.find(' ');
    require(i, "Empty Mass");
    out.push_back(line.substr(0, i));
    if (i == Word::npos)
      break;
    line.remove_prefix(i + 1);
  }
  require(!out.empty() && out.size() + 3 < UINT32_MAX, "Invalid row length");
  return out;
}

Word phrase(const Row &r, Id site, Id w) {
  auto start = r[site].data();
  auto last = r[site + w - 1];
  return Word(start, last.data() + last.size() - start);
}

// Count spellings as written, independently of which words changed. End
// each run after a bounded number of distinct spellings and merge in order.
struct Pair {
  Count a = 0, b = 0;
};
using Counts = std::unordered_map<std::string, Pair>;

struct Runs {
  Path folder;
  Id parts = 0, limit;
  Counts counts;
  Path part(Id i) const { return folder / ("vocab." + std::to_string(i)); }
  Runs(Path folder, Id limit) : folder(std::move(folder)), limit(limit) {}
  void add(const Row &r, bool old, bool fresh) {
    for (Word word : r) {
      auto &x = counts[std::string(word)];
      x.a += old;
      x.b += fresh;
      if (counts.size() >= limit)
        flush();
    }
  }
  void flush() {
    if (counts.empty())
      return;
    std::vector<std::pair<Word, Pair>> order;
    order.reserve(counts.size());
    for (const auto &[word, p] : counts)
      order.emplace_back(word, p);
    std::sort(order.begin(), order.end(),
              [](const auto &a, const auto &b) { return a.first < b.first; });
    auto out = writer(part(parts++));
    for (auto &[w, x] : order)
      out << w << '\t' << x.a << '\t' << x.b << '\n';
    out.close();
    counts.clear();
  }
  void merge() {
    flush();
    require(parts > 0, "Empty source");
    struct Input {
      std::ifstream f;
      std::string word;
      Pair amount;
      void next() {
        if (!(f >> word >> amount.a >> amount.b)) {
          if (!f.eof())
            throw std::runtime_error("Invalid vocabulary part");
          word.clear();
        }
      }
    };
    std::vector<Input> sources(parts);
    for (Id i = 0; i < parts; ++i) {
      auto &in = sources[i];
      in.f.open(part(i));
      in.f.exceptions(std::ios::badbit);
      in.next();
    }
    Table words(folder, "counts");
    while (true) {
      Word best;
      for (auto &in : sources)
        if (best.empty() || (!in.word.empty() && in.word < best))
          best = in.word;
      if (best.empty())
        break;
      std::string key(best);
      Pair sum;
      for (auto &in : sources)
        if (in.word == key) {
          sum.a += in.amount.a;
          sum.b += in.amount.b;
          in.next();
        }
      words.add(key + '\t' + std::to_string(sum.a), sum.b);
    }
    words.close();
  }
};

// The earlier and later rows use independent integer positions. Move the
// origin to each new token. At each earlier occurrence count the matching
// positions immediately to its left, then retain the longest agreement.
// Moving from right to left avoids overwriting a simultaneous match.
struct Site {
  Id pos = 0, width = 0;
  bool beginning = false, tied = false;
  bool anchored() const { return !tied && (beginning || width >= 2); }
};
struct Match {
  Id time = 0, width = 0;
};
struct Positions {
  std::unordered_map<Word, std::vector<Id>> sites;
  std::vector<Match> same;
  explicit Positions(const Row &a) : same(a.size() + 1) {
    for (Id p = 0; p < a.size(); ++p)
      sites[a[p]].push_back(p + 1);
  }
  Site at(Word current, Id cut) {
    Site best;
    auto found = sites.find(current);
    if (found == sites.end())
      return best;
    auto &v = found->second;
    for (auto it = v.rbegin(); it != v.rend(); ++it) {
      Id i = *it;
      auto q = same[i - 1];
      Id w = q.time + 1 == cut ? q.width + 1 : 1;
      same[i] = {cut, w};
      bool all = w == cut && i == cut;
      if (std::tie(w, all) > std::tie(best.width, best.beginning))
        best = {i, w, all, false};
      else if (std::tie(w, all) == std::tie(best.width, best.beginning))
        best.tied = true;
    }
    return best;
  }
};

constexpr std::array<std::pair<Id, Id>, 3> spans = {{{1, 1}, {1, 2}, {2, 1}}};

// Input is tokenized UTF-8. Drop exactly the first code point, whether
// it occupies one or several bytes.
Word tail(Word word) {
  size_t i = 1;
  while (i < word.size() &&
         (static_cast<unsigned char>(word[i]) & 0xc0u) == 0x80u)
    ++i;
  return word.substr(i);
}

struct Collector {
  Runs runs;
  Stream edits, rows, next, multiple, seams;
  Count pairs = 0, same = 0, old_words = 0, new_words = 0, intervals = 0,
        changed = 0;
  Collector(const Path &base, Id limit)
      : runs(base, limit), edits(writer(base / "intervals.tsv")),
        rows(writer(base / "openings.tsv")), next(writer(base / "next.tsv")),
        multiple(writer(base / "multiple.tsv")),
        seams(writer(base / "seams.tsv")) {}
  bool observe(Word page, Word row, const Row &a, const Row &b) {
    Positions old(a);
    bool retain = false;
    for (Id j = 0; j < b.size(); ++j) {
      auto site = j ? old.at(b[j - 1], j) : Site{0, 0, true, false};
      Id i = site.pos;
      if (!site.anchored() || i >= a.size() || a[i] == b[j])
        continue;
      // Keep the immediate continuation of an initial-letter change even
      // when no later word agrees or the paragraph ends right there.
      if (tail(a[i]) == tail(b[j])) {
        next << page << '\t' << row << '\t' << i << '\t' << j << '\t' << a[i]
             << '\t' << b[j] << '\t' << (i + 1 < a.size() ? a[i + 1] : Word{})
             << '\t' << (j + 1 < b.size() ? b[j + 1] : Word{}) << '\n';
      }
      // If the prefix is one complete old word, either a newly observed
      // space or the first character in place of a space can signal a move.
      if (a[i].starts_with(b[j]) || b[j].starts_with(a[i])) {
        seams << page << '\t' << row << '\t' << i << '\t' << j << '\t'
              << (i ? a[i - 1] : Word{}) << '\t' << a[i] << '\t'
              << (i + 1 < a.size() ? a[i + 1] : Word{}) << '\t'
              << (i + 2 < a.size() ? a[i + 2] : Word{}) << '\t' << b[j] << '\t'
              << (j + 1 < b.size() ? b[j + 1] : Word{}) << '\n';
      }
      // A row with two or more consecutive changes cannot contribute to
      // the initial one-word inventory at this position.
      for (Id w = 2; w <= 6 && i + w + 2 <= a.size() && j + w + 2 <= b.size();
           ++w) {
        if (a[i + w - 1] == b[j + w - 1])
          break;
        if (a[i + w] == b[j + w] && a[i + w + 1] == b[j + w + 1])
          multiple << page << '\t' << row << '\t' << i << '\t' << j << '\t'
                   << phrase(a, i, w) << '\t' << phrase(b, j, w) << '\n';
      }
      for (auto [w, v] : spans) {
        if (i + w + 2 > a.size() || j + v + 2 > b.size() ||
            a[i + w - 1] == b[j + v - 1] || a[i + w] != b[j + v] ||
            a[i + w + 1] != b[j + v + 1])
          continue;
        auto x = phrase(a, i, w), y = phrase(b, j, v);
        edits << page << '\t' << row << '\t' << i << '\t' << j << '\t'
              << (i ? a[i - 1] : Word{}) << '\t' << x << '\t' << y << '\t'
              << a[i + w] << '\n';
        ++intervals;
        // This byte check is an upper bound for the later code-point
        // test. Any shared nonempty prefix or suffix passes it.
        if (x.front() == y.front() || x.back() == y.back())
          retain = true;
      }
    }
    return retain;
  }
  void accept(const std::string &line) {
    Word second(line);
    Word page = field(second);
    field(second);
    Word row = field(second);
    field(second);
    Word first = field(second);
    require(second.find('\t') == Word::npos, "Too many columns");
    auto a = split(first);
    bool equal = first == second;
    runs.add(a, true, equal);
    ++pairs;
    old_words += a.size();
    if (equal) {
      ++same;
      new_words += a.size();
      return;
    }
    auto b = split(second);
    runs.add(b, false, true);
    new_words += b.size();
    if (observe(page, row, a, b)) {
      rows << line << '\n';
      ++changed;
    }
  }
  void finish() {
    edits.close();
    rows.close();
    next.close();
    multiple.close();
    seams.close();
    runs.merge();
    for (auto name : {"literal", "XL", "XR", "XLR", "L", "R", "LR"})
      literal(runs.folder, intervals, name);
    std::cout << "pairs\t" << pairs << "\nidentical\t" << same << "\nold\t"
              << old_words << "\nnew\t" << new_words << "\nintervals\t"
              << intervals << "\npossible\t" << changed << '\n';
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4, "Use collect TRAIN NEW_FOLDER VOCABULARY_RUN_LIMIT");
  std::ifstream source(argv[1]);
  require(bool(source), "Missing input");
  source.exceptions(std::ios::badbit);
  Collector c(argv[2], std::stoul(argv[3]));
  std::string line;
  while (std::getline(source, line))
    c.accept(line);
  require(source.eof(), "Truncated source");
  c.finish();
} catch (std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
