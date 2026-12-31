// Positions in the paragraph and at matching sites in other articles.
// See files.md for the shared on-disk formats.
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

namespace prose {
using Id = uint32_t;
using Path = std::filesystem::path;
using Span = std::span<const Id>;
constexpr Id horizon = 6;
constexpr Id missing = UINT32_MAX;
using Reply = std::array<Id, horizon>;

inline void require(bool ok, const std::string &reason) {
  if (!ok)
    throw std::runtime_error(reason);
}

static_assert(std::endian::native == std::endian::little);
template <class T> class File {
  std::span<const T> items;

public:
  explicit File(const Path &path) {
    size_t bytes = std::filesystem::file_size(path);
    require(bytes % sizeof(T) == 0, path.string());
    if (!bytes)
      return;
    int fd = open(path.c_str(), O_RDONLY);
    require(fd >= 0, path.string());
    auto p = mmap(nullptr, bytes, PROT_READ, MAP_SHARED, fd, 0);
    close(fd);
    require(p != MAP_FAILED, path.string());
    items = std::span(static_cast<const T *>(p), bytes / sizeof(T));
  }
  File(const File &) = delete;
  File &operator=(const File &) = delete;
  ~File() {
    if (!items.empty())
      munmap(const_cast<T *>(items.data()), items.size_bytes());
  }
  auto size() const { return items.size(); }
  const T &operator[](size_t i) const {
    if (i >= items.size())
      throw std::out_of_range("Index out of range");
    return items[i];
  }
  auto view() const { return items; }
};

struct Text {
  File<Id> words, starts;
  explicit Text(const Path &path)
      : words(path / "text"), starts(path / "starts") {
    require(starts.size() >= 1 && starts[0] == 2 &&
                starts[rows()] == words.size() && !words[0] && !words[1] &&
                words.size() < missing,
            "Invalid paragraph index");
  }
  Id rows() const { return starts.size() - 1; }
  Id tokens() const { return words.size() - rows() - 2; }
  Id row_at(Id pos) const {
    auto s = starts.view();
    if (pos < 2 || pos >= s.back())
      throw std::out_of_range("Offset outside text");
    return std::upper_bound(s.begin(), s.end(), pos) - s.begin() - 1;
  }
  Span row(Id i) const {
    Id a = starts[i], z = starts[i + 1];
    if (a + 1 >= z || words[z - 1] != 0)
      throw std::runtime_error("Invalid paragraph");
    return words.view().subspan(a, z - a - 1);
  }
};

inline Reply abstention() {
  Reply out;
  out.fill(missing);
  return out;
}

inline Reply after(Span data, Id origin) {
  if (!origin)
    return abstention();
  Reply out{};
  for (auto &x : out) {
    if (++origin >= data.size())
      throw std::out_of_range("Unterminated paragraph");
    x = data[origin];
    if (!x)
      break;
  }
  return out;
}

struct Literal {
  Id width, n, pages, whole, votes, column, first_votes, flags;
  Id count() const { return width >= 3 && n <= 256 ? n : 0; }
  Reply answer(Span words, bool by_column) const {
    return after(words, by_column ? column : whole);
  }
};
struct Written {
  Id number;
  Reply proposal;
};
static_assert(sizeof(Literal) == sizeof(Id) * 8);
static_assert(sizeof(Written) == sizeof(Id) * 7);

class Binary {
  std::ofstream stream;

public:
  explicit Binary(const Path &name) : stream(name, std::ios::binary) {
    stream.exceptions(std::ios::badbit | std::ios::failbit);
  }
  template <class T> void add(const T &x) {
    static_assert(std::is_trivially_copyable_v<T>);
    stream.write(reinterpret_cast<const char *>(&x), sizeof(T));
  }
  void close() { stream.close(); }
};

struct Source {
  Path root;
  std::string split;
  Path index() const { return root / "links" / "index"; }
  Path dir() const { return root / "prose"; }
  Path target() const { return dir() / split; }
  Path table(const std::string &part, const std::string &name) const {
    return dir() / part / (split + "." + name);
  }
};

struct Prompt {
  Id number, row, cut;
  Span prefix;
};
} // namespace prose
