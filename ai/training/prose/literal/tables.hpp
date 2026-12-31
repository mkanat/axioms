// Existing training position index, unlabelled prompts, and physical ledgers.
#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fcntl.h>
#include <filesystem>
#include <fstream>
#include <span>
#include <stdexcept>
#include <string>
#include <sys/mman.h>
#include <unistd.h>
#include <vector>

namespace literal {
using Id = std::uint32_t;
using Wide = std::uint64_t;
using View = std::span<const Id>;
using Path = std::filesystem::path;
static_assert(std::endian::native == std::endian::little);
constexpr Id horizon = 6;
constexpr Id witness_limit = 256;

template <class T> struct Map {
  T *base = nullptr;
  size_t n;
  explicit Map(const Path &path, bool writing = false, size_t size = 0)
      : n(writing ? size : std::filesystem::file_size(path) / sizeof(T)) {
    if (!writing && n * sizeof(T) != std::filesystem::file_size(path))
      throw std::runtime_error("Truncated record in " + path.string());
    int fd = open(path.c_str(), writing ? O_CREAT | O_RDWR | O_TRUNC : O_RDONLY,
                  0644);
    if (fd < 0)
      throw std::runtime_error("Cannot open " + path.string());
    if (writing && ftruncate(fd, n * sizeof(T))) {
      close(fd);
      throw std::runtime_error("Cannot size " + path.string());
    }
    if (n)
      base = static_cast<T *>(mmap(nullptr, n * sizeof(T),
                                   writing ? PROT_READ | PROT_WRITE : PROT_READ,
                                   writing ? MAP_SHARED : MAP_PRIVATE, fd, 0));
    close(fd);
    if (base == MAP_FAILED)
      throw std::runtime_error("Cannot map " + path.string());
  }
  Map(const Map &) = delete;
  Map &operator=(const Map &) = delete;
  ~Map() {
    if (n)
      munmap(base, n * sizeof(T));
  }
  std::span<const T> data() const { return {base, n}; }
  void flush() const {
    if (n && msync(base, n * sizeof(T), MS_SYNC))
      throw std::runtime_error("Cannot write output table");
  }
};

struct Reply {
  Id width = 0, sites = 0, pages = 0;
  Id whole = 0, votes = 0, column = 0, first_votes = 0, flags = 0;
  bool compact() const { return width >= 3 && sites <= witness_limit; }
};
static_assert(sizeof(Reply) == 8 * sizeof(Id));
struct Answer {
  Reply choice;
  Wide offset = 0;
};
struct Request {
  Id pos, number;
};
using Batch = std::span<const Request>;

struct Queries {
  Map<Id> sequence;
  View text;
  std::vector<Request> openings;
  Queries(const Path &base, Id limit)
      : sequence(base / "text"), text(sequence.data()) {
    Map<Id> starts(base / "starts");
    if (!starts.n || starts.base[0] != 2 ||
        starts.data().back() != text.size() || text.size() >= UINT32_MAX ||
        text[0] || text[1])
      throw std::runtime_error("Invalid query directory");
    Id total = text.size() - starts.n - 1;
    if (!limit)
      limit = total;
    if (limit > total)
      throw std::runtime_error("Too many openings requested");
    openings.reserve(limit);
    for (Id r = 0; r + 1 < starts.n && openings.size() < limit; ++r) {
      Id start = starts.base[r], stop = starts.base[r + 1];
      if (stop <= start || stop > text.size() || text[stop - 1])
        throw std::runtime_error("Bad query row");
      for (Id p = start; p + 1 < stop && openings.size() < limit; ++p) {
        if (!text[p])
          throw std::runtime_error("End in interior");
        openings.push_back({p, p - r - 2});
      }
    }
    if (openings.size() != limit)
      throw std::runtime_error("Missing request");
    // Sorting is a work-sharing device. No comparison can read to the
    // right of either visible cut or beyond a paragraph boundary.
    std::sort(openings.begin(), openings.end(), [&](Request a, Request b) {
      Id i = a.pos, j = b.pos;
      while (text[i] && text[i] == text[j]) {
        --i;
        --j;
      }
      return text[i] < text[j];
    });
  }
};

// A block wholly inside a page needs a single lookup. At a boundary walk
// forward through the page starts. Empty pages have no postings.
struct Pages {
  static constexpr Id width = 64, flag = 1u << 31;
  std::vector<Id> begin, index;
  Pages(const Path &train, const Path &page_file, View text) {
    Map<Id> rows(train / "starts"), ids(page_file);
    if (rows.n != ids.n + 1 || !ids.n || rows.data().front() != 2 ||
        rows.data().back() != text.size())
      throw std::runtime_error("Invalid training row map");
    for (Id r = 0; r < ids.n; ++r) {
      Id p = rows.base[r], z = rows.base[r + 1];
      if (z <= p || z > text.size() || text[z - 1] ||
          (r && ids.base[r] < ids.base[r - 1]))
        throw std::runtime_error("Invalid training boundary");
      if (!r || ids.base[r] != ids.base[r - 1])
        begin.push_back(p);
    }
    if (begin.size() >= flag)
      throw std::runtime_error("Too many page numbers");
    begin.push_back(text.size());
    index.reserve((text.size() + width - 1) / width);
    Id page = 0;
    for (size_t p = 0; p < text.size(); p += width) {
      while (begin[page + 1] <= p)
        ++page;
      index.push_back(page | (begin[page + 1] < p + width ? flag : 0));
    }
  }
  Id at(Id p) const {
    Id i = index[p / width];
    if (i < flag)
      return i;
    i -= flag;
    while (begin[i + 1] <= p)
      ++i;
    return i;
  }
  bool three(View posts) const {
    if (posts.size() < 3)
      return false;
    Id first = at(posts[0]), second = first;
    for (Id p : posts.subspan(1)) {
      Id j = at(p);
      if (j == first || j == second)
        continue;
      if (second != first)
        return true;
      second = j;
    }
    return false;
  }
};

struct Training {
  Map<Id> words, offsets, sites;
  View text, counts, positions;
  Pages pages;
  Training(const Path &directory, const Path &page_file)
      : words(directory / "text"), offsets(directory / "counts"),
        sites(directory / "positions"), text(words.data()),
        counts(offsets.data()), positions(sites.data()),
        pages(directory, page_file, text) {
    if (text.size() >= UINT32_MAX || text.size() < 2 || text[0] || text[1] ||
        counts.size() < 2 || counts[0] || counts[1] ||
        counts.back() != positions.size() ||
        !std::is_sorted(counts.begin(), counts.end()))
      throw std::runtime_error("Bad training index");
  }
  View occurrences(Id token) const {
    if (token >= counts.size() - 1)
      return {};
    return positions.subspan(counts[token], counts[token + 1] - counts[token]);
  }
};

struct Ledger {
  Map<Reply> choices;
  Map<Wide> addresses;
  Ledger(const Path &dir, const std::string &name, size_t n)
      : choices(dir / name, true, n),
        addresses(dir / (name + ".offsets"), true, n) {}
  void put(Batch requests, const Answer &a) {
    for (auto q : requests) {
      choices.base[q.number] = a.choice;
      if (a.choice.compact())
        addresses.base[q.number] = a.offset;
    }
  }
};

} // namespace literal
