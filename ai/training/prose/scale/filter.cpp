// Project complete training articles, keeping the original order of every
// position. A projection consequently preserves the sorted posting order too.
#include "../position.hpp"
#include <charconv>
#include <iostream>
#include <memory>
#include <string_view>
#include <vector>

namespace {
using namespace prose;
constexpr size_t levels = 5;
constexpr size_t draws = 2 * levels;

// Write long runs of positions without a stream operation per token.
struct Sequence {
  std::ofstream file;
  std::array<Id, 16384> pending;
  size_t n = 0;
  Id total = 0;
  explicit Sequence(const Path &path) : file(path, std::ios::binary) {
    file.exceptions(std::ios::badbit | std::ios::failbit);
  }
  void flush() {
    file.write(reinterpret_cast<const char *>(pending.data()), n * sizeof(Id));
    n = 0;
  }
  void add(Id pos) {
    pending[n++] = pos;
    ++total;
    if (n == pending.size())
      flush();
  }
  void close() {
    flush();
    file.close();
  }
};

// The six tabs separate ID, revision, shard, row, start, stop, then
// title and URL. Update only the start and stop of the paragraph interval.
struct Metadata {
  std::string_view before, after;
  Id start = 0, stop = 0;
  static Id number(std::string_view x) {
    Id n;
    auto z = x.data() + x.size();
    auto [p, e] = std::from_chars(x.data(), z, n);
    if (e != std::errc{} || p != z)
      throw std::runtime_error("Bad page boundary");
    return n;
  }
  explicit Metadata(std::string_view line) {
    size_t pos = 0;
    for (Id i = 0; i < 6; ++i) {
      auto j = line.find('\t', pos);
      if (j == line.npos)
        throw std::runtime_error("Missing page fields");
      if (i == 3)
        before = line.substr(0, j + 1);
      if (i == 4)
        start = number(line.substr(pos, j - pos));
      if (i == 5) {
        stop = number(line.substr(pos, j - pos));
        after = line.substr(j);
      }
      pos = j + 1;
    }
  }
};

struct Draw {
  std::string label;
  Sequence positions, counts, starts, pages, original;
  std::ofstream text, metadata;
  Binary offsets;
  Id next = 2, empty = 0, spellings = 0, previous = 0;
  explicit Draw(const Path &dir)
      : label(dir.filename()), positions(dir / "links/index/positions"),
        counts(dir / "links/index/counts"), starts(dir / "links/index/starts"),
        pages(dir / "prose/train/pages"),
        original(dir / "prose/train/original"),
        text(dir / "links/index/text", std::ios::binary),
        metadata(dir / "links/train.pages", std::ios::binary),
        offsets(dir / "links/train.pages.idx") {
    text.exceptions(std::ios::badbit | std::ios::failbit);
    metadata.exceptions(std::ios::badbit | std::ios::failbit);
    uint64_t zero = 0;
    text.write(reinterpret_cast<const char *>(&zero), sizeof(zero));
    starts.add(next);
    counts.add(0);
  }
  void article(const Metadata &m, Id source) {
    original.add(source);
    offsets.add(uint64_t(metadata.tellp()));
    metadata << m.before << pages.total << '\t'
             << (pages.total + (m.stop - m.start)) << m.after << '\n';
    empty += m.start == m.stop;
  }
  void row(Span words) {
    text.write(reinterpret_cast<const char *>(words.data()),
               words.size_bytes());
    next += words.size();
    starts.add(next);
    pages.add(original.total - 1);
  }
  void text_done() {
    offsets.add(uint64_t(metadata.tellp()));
    offsets.close();
    metadata.close();
    text.close();
    starts.close();
    pages.close();
    original.close();
    require(pages.total && starts.total == pages.total + 1,
            "Projection lacks paragraphs");
  }
  void end_mass() {
    counts.add(positions.total);
    spellings += positions.total > previous;
    previous = positions.total;
  }
  void finish() {
    counts.close();
    positions.close();
    require(positions.total + pages.total + 2 == next,
            "Different text and posting sizes");
    std::cout << label << '\t' << original.total << '\t' << empty << '\t'
              << pages.total << '\t' << positions.total << '\t' << spellings
              << '\n';
  }
};

using Writers = std::array<std::unique_ptr<Draw>, draws>;

struct Page {
  Id first, stop, code;
  // Each included coordinate is shifted by a constant within this article.
  // The last step on either side contains the full corresponding half.
  std::array<Id, levels> removed{};
  Id end() const { return code < levels ? levels : draws; }
};

void project(const Path &base, const Path &mask, Writers &target,
             std::vector<Page> &entries) {
  Path dir = base / "links/index";
  File<uint8_t> group(mask);
  File<Id> starts(dir / "starts"), pages(base / "prose/train/pages");
  require(starts.size() == pages.size() + 1 && starts[0] == 2 &&
              starts[pages.size()] ==
                  std::filesystem::file_size(dir / "text") / sizeof(Id) &&
              std::filesystem::file_size(dir / "text") % sizeof(Id) == 0 &&
              starts[pages.size()] < missing && group.size() < missing,
          "Incompatible input tables");
  std::ifstream metadata(base / "links/train.pages");
  std::ifstream source(dir / "text", std::ios::binary);
  source.exceptions(std::ios::badbit | std::ios::failbit);
  uint64_t prefix;
  source.read(reinterpret_cast<char *>(&prefix), sizeof(prefix));
  require(prefix == 0, "Missing leading boundaries");
  std::vector<Id> words;
  Id row = 0;
  entries.reserve(group.size());
  std::string line;
  for (Id i = 0; i < group.size(); ++i) {
    if (!std::getline(metadata, line))
      throw std::runtime_error("Missing article");
    Metadata m(line);
    if (m.start != row || m.stop < m.start || m.stop > pages.size() ||
        group[i] >= draws)
      throw std::runtime_error("Invalid article interval or draw");
    Page page{starts[m.start], starts[m.stop], group[i]};
    for (Id k = page.code; k < page.end(); ++k) {
      auto &out = *target[k];
      if (page.first < out.next)
        throw std::runtime_error("Increasing projection size");
      page.removed[k % levels] = page.first - out.next;
      out.article(m, i);
    }
    if (m.start < m.stop)
      entries.push_back(page);
    for (; row < m.stop; ++row) {
      Id first = starts[row], stop = starts[row + 1];
      if (pages[row] != i || stop <= first + 1 || stop > page.stop)
        throw std::runtime_error("Wrong paragraph or source");
      words.resize(stop - first);
      source.read(reinterpret_cast<char *>(words.data()),
                  words.size() * sizeof(Id));
      if (words.back() ||
          std::find(words.begin(), words.end() - 1, 0u) != words.end() - 1)
        throw std::runtime_error("Misplaced paragraph boundary");
      for (Id k = page.code; k < page.end(); ++k)
        target[k]->row(words);
    }
  }
  require(!std::getline(metadata, line) && metadata.eof() &&
              row == pages.size(),
          "Unassigned articles");
  for (auto &out : target)
    out->text_done();
  std::cerr << "Projected training text\n";
}

// On a random posting, look up the page covering the start of its block,
// then advance over the few page boundaries, if any, before the posting.
struct ByPage {
  static constexpr size_t width = 128, batch = 16384;
  const std::vector<Page> &pages;
  std::vector<Id> initial;
  std::array<Id, batch> sites, guess;
  explicit ByPage(const std::vector<Page> &p) : pages(p) {
    auto n = pages.back().stop;
    initial.resize((n + width - 1) / width);
    Id page = 0;
    for (size_t i = 0; i < initial.size(); ++i) {
      while (pages.at(page).stop <= i * width)
        ++page;
      initial[i] = page;
    }
  }
  void route(std::ifstream &input, Writers &target, size_t n) {
    input.read(reinterpret_cast<char *>(sites.data()), n * sizeof(Id));
    for (size_t i = 0; i < n; ++i) {
      if (sites[i] >= pages.back().stop)
        throw std::runtime_error("Invalid posting");
      __builtin_prefetch(initial.data() + sites[i] / width);
    }
    for (size_t i = 0; i < n; ++i) {
      guess[i] = initial[sites[i] / width];
      __builtin_prefetch(pages.data() + guess[i]);
    }
    for (size_t i = 0; i < n; ++i) {
      Id p = sites[i], q = guess[i];
      while (pages[q].stop <= p)
        ++q;
      auto &page = pages[q];
      if (p < page.first || p + 1 == page.stop)
        throw std::runtime_error("Posting outside article");
      for (Id k = page.code; k < page.end(); ++k)
        target[k]->positions.add(p - page.removed[k % levels]);
    }
  }
  void lists(const Path &dir, Writers &target) {
    File<Id> counts(dir / "counts");
    require(counts.size() >= 2 && !counts[0] && !counts[1] &&
                counts[counts.size() - 1] * sizeof(Id) ==
                    std::filesystem::file_size(dir / "positions"),
            "Invalid posting count");
    std::ifstream input(dir / "positions", std::ios::binary);
    input.exceptions(std::ios::badbit | std::ios::failbit);
    uint64_t progress = 0;
    for (size_t i = 1; i < counts.size(); ++i) {
      if (counts[i] < counts[i - 1])
        throw std::runtime_error("Unsorted offsets");
      Id n = counts[i] - counts[i - 1];
      while (n) {
        Id run = std::min<size_t>(n, batch);
        route(input, target, run);
        n -= run;
      }
      for (auto &out : target)
        out->end_mass();
      if (counts[i] - progress >= 250000000) {
        progress = counts[i];
        std::cerr << progress << " postings\n";
      }
    }
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == int(3 + draws),
          "Expected base, article groups and ten outputs");
  Writers target;
  for (size_t k = 0; k < draws; ++k)
    target[k] = std::make_unique<Draw>(argv[3 + k]);
  std::vector<Page> entries;
  project(argv[1], argv[2], target, entries);
  ByPage order(entries);
  order.lists(Path(argv[1]) / "links/index", target);
  std::cout << "tag\tarticles\tempty\tparagraphs\ttokens\tspellings\n";
  for (auto &out : target)
    out->finish();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
