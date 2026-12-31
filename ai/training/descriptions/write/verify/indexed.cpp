// Check all physical positions, then use the checked order to find each
// longest run by the two neighbors of a whole-suffix insertion point.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fcntl.h>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <numeric>
#include <span>
#include <sstream>
#include <stdexcept>
#include <sys/mman.h>
#include <tuple>
#include <unistd.h>
#include <unordered_set>
#include <vector>

namespace {
using U = uint32_t;
using Path = std::filesystem::path;
using Words = std::span<const U>;
void require(bool ok, const char *why) {
  if (!ok)
    throw std::runtime_error(why);
}

class Array {
  Words contents;

public:
  explicit Array(const Path &p) {
    size_t bytes = std::filesystem::file_size(p);
    require(bytes && bytes % 4 == 0 && bytes / 4 < UINT32_MAX, "Array size");
    int file = open(p.c_str(), O_RDONLY);
    require(file >= 0, "Opening array");
    auto memory = mmap(nullptr, bytes, PROT_READ, MAP_PRIVATE, file, 0);
    close(file);
    require(memory != MAP_FAILED, "Mapping array");
    contents = Words(static_cast<const U *>(memory), bytes / 4);
  }
  Array(const Array &) = delete;
  Array &operator=(const Array &) = delete;
  ~Array() { munmap(const_cast<U *>(contents.data()), contents.size_bytes()); }
  Words data() const { return contents; }
};

class Table {
  Array tokens, rows, sorted, groups;

public:
  Words text, starts, sites, counts;

  explicit Table(const Path &base)
      : tokens(base / "text"), rows(base / "starts"), sorted(base / "sites"),
        groups(base / "counts"), text(tokens.data()), starts(rows.data()),
        sites(sorted.data()), counts(groups.data()) {}

  void check(U vocabulary, U cap) const {
    require(text.size() >= 3 && !text[0] && !text[1] && !text.back(),
            "Text boundaries");
    require(starts.front() == 2 && starts.back() == text.size(), "Starts");
    for (size_t i = 1; i < starts.size(); ++i)
      require(starts[i - 1] < starts[i] && starts[i] <= text.size() &&
                  !text[starts[i] - 1],
              "Incorrect row start");
    size_t zeros = std::ranges::count(text, 0u);
    require(zeros == starts.size() + 1 && zeros + sites.size() == text.size(),
            "Number of sites");
    require(counts.size() == size_t(vocabulary) + 1 && !counts[0] &&
                !counts[1] && counts.back() == sites.size(),
            "Group boundaries");
    // Each site is valid and increasing in a strict total order. Thus there
    // are no duplicates. The site count above also rules out omissions.
    for (U w = 1; w < vocabulary; ++w) {
      require(counts[w] <= counts[w + 1] && counts[w + 1] <= sites.size(),
              "Decreasing group boundary");
      for (U i = counts[w]; i < counts[w + 1]; ++i) {
        U b = sites[i];
        require(b < text.size() && text[b] == w, "Wrong initial Mass");
        if (i == counts[w])
          continue;
        U a = sites[i - 1], n = 1;
        while (n < cap && text[a + n] && text[a + n] == text[b + n])
          ++n;
        bool tied = n == cap || text[a + n] == text[b + n];
        require(tied ? a < b : text[a + n] < text[b + n], "Order or duplicate");
      }
    }
  }

  void check_initial(Words initial) const {
    size_t j = 0;
    for (U pos : sites)
      if (!text[pos - 1])
        require(j < initial.size() && initial[j++] == pos,
                "Wrong description beginning");
    require(j == initial.size(), "Extra description beginnings");
  }
};

struct Range {
  U offset, width;
  Words sites;
  auto rank() const { return std::tuple{-int(width), sites.size(), offset}; }
};

struct Anchor {
  U page, here, there, width, extra;
  auto rank() const {
    return std::tuple{-int(width), -int(extra), page, here, there};
  }
};

class Search {
  Words text, starts, sites;
  static constexpr U cap = 48;

  U common(U p, Words q) const {
    U n = 0;
    while (n < q.size() && text[p + n] == q[n])
      ++n;
    return n;
  }

  U point(Words q, bool after) const {
    auto first = std::partition_point(sites.begin(), sites.end(), [&](U pos) {
      U n = common(pos, q);
      return n == q.size() ? after : text[pos + n] < q[n];
    });
    return first - sites.begin();
  }

  std::vector<Range> windows(Words line) const {
    std::vector<Range> result;
    for (U i = 0; i < line.size(); ++i) {
      auto q = line.subspan(i, std::min<size_t>(line.size() - i, cap));
      U pivot = point(q, false);
      U left = pivot ? common(sites[pivot - 1], q) : 0;
      U right = pivot < sites.size() ? common(sites[pivot], q) : 0;
      U width = std::max(left, right);
      if (!width)
        continue;
      Words shared = q.first(width);
      U first = point(shared, false), stop = point(shared, true);
      require(first < stop, "Lost a shared prefix");
      result.push_back({i, width, sites.subspan(first, stop - first)});
    }
    std::ranges::sort(result, {}, &Range::rank);
    if (result.size() > 64)
      result.resize(64);
    return result;
  }

  Anchor anchor(Words line, U a, U k, U p) const {
    auto boundary = std::upper_bound(starts.begin(), starts.end(), p);
    U page = boundary - starts.begin() - 1;
    U b = p - starts[page], end = starts[page + 1] - 1;
    auto equal = [&](U x, U y, U length) {
      auto q = line.subspan(x, length);
      return std::inner_product(q.begin(), q.end(), text.begin() + y, U(0),
                                std::plus<>{}, std::equal_to<>{});
    };
    U preceding = std::min({16u, a, b});
    U following = std::min<size_t>({16u, line.size() - a - k, end - p - k});
    U extra = (a == b) + (line.size() - a == end - p) +
              equal(a - preceding, p - preceding, preceding) +
              equal(a + k, p + k, following);
    return {page, a, b, k, extra};
  }

public:
  uint64_t examined = 0, sampled = 0, retained = 0;
  U blank = 0;

  explicit Search(const Table &t)
      : text(t.text), starts(t.starts), sites(t.sites) {}

  void check(U ordinal, Words line, std::ifstream &evidence) {
    auto selected = windows(line);
    std::vector<Anchor> candidates;
    for (auto range : selected) {
      U best = selected.front().width;
      bool longest = range.width == best;
      if (!longest && (range.width < 3 || range.width + 2 < best))
        continue;
      U n = std::min<size_t>(range.sites.size(), longest ? 2048 : 128);
      sampled += n < range.sites.size();
      for (uint64_t j = 0; j < n; ++j) {
        auto p = range.sites[j * range.sites.size() / n];
        candidates.push_back(anchor(line, range.offset, range.width, p));
      }
    }
    examined += candidates.size();
    blank += candidates.empty();
    std::ranges::sort(candidates, {}, &Anchor::rank);
    std::unordered_set<U> pages;
    for (auto a : candidates) {
      if (!pages.insert(a.page).second)
        continue;
      std::string row;
      if (!std::getline(evidence, row))
        throw std::runtime_error("Missing evidence at " +
                                 std::to_string(ordinal));
      std::istringstream stream(row);
      std::array<U, 6> expected{ordinal, a.page,  a.here,
                                a.there, a.width, a.extra};
      for (U want : expected) {
        U seen;
        if (!(stream >> seen) || seen != want)
          throw std::runtime_error("Different evidence at " +
                                   std::to_string(ordinal));
      }
      ++retained;
      if (pages.size() == 256)
        break;
    }
  }
};

} // namespace

int main(int argc, char **argv) try {
  static_assert(std::endian::native == std::endian::little);
  require(argc == 3, "Expected index path and records");
  Path base(argv[1]);
  std::ifstream dictionary(base / "words");
  require(bool(dictionary), "Cannot read vocabulary");
  U vocab = std::count(std::istreambuf_iterator<char>(dictionary),
                       std::istreambuf_iterator<char>(), '\n');
  require(vocab > 1, "Missing vocabulary");
  size_t short_rows = 0;
  {
    Table t(base / "short");
    Array beginnings(base / "initial");
    t.check(vocab, UINT32_MAX);
    t.check_initial(beginnings.data());
    short_rows = t.starts.size();
    std::cout << "description_sites " << t.sites.size() << "\n"
              << "description_starts " << beginnings.data().size() << "\n";
  }
  Table paragraphs(base / "source");
  paragraphs.check(vocab, 48);
  require(paragraphs.starts.size() == short_rows, "Different article counts");
  std::cout << "source_sites " << paragraphs.sites.size() << "\n";
  Search search(paragraphs);
  std::ifstream evidence(argv[2]);
  require(bool(evidence), "Cannot read evidence");
  std::string line;
  U rows = 0;
  while (std::getline(std::cin, line)) {
    std::istringstream stream(line);
    std::vector<U> query;
    U w;
    while (stream >> w) {
      require(w != 0, "Embedded End");
      query.push_back(w);
    }
    require(stream.eof(), "Malformed paragraph");
    search.check(rows++, query, evidence);
  }
  require(!std::getline(evidence, line) && evidence.eof(), "Extra evidence");
  std::cout << "paragraphs " << rows << "\n"
            << "checked_positions " << search.examined << "\n"
            << "sampled_intervals " << search.sampled << "\n"
            << "fallback_blank " << search.blank << "\n"
            << "retained " << search.retained << "\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << "\n";
  return 1;
}
