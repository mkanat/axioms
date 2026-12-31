// Independent reading of the public contracts in ../../files.md.
#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <cstring>
#include <fcntl.h>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <optional>
#include <span>
#include <stdexcept>
#include <string>
#include <string_view>
#include <sys/mman.h>
#include <unistd.h>
#include <vector>
namespace audit {
using Id = std::uint32_t;
using Wide = std::uint64_t;
using Path = std::filesystem::path;
using Words = std::span<const Id>;
using Six = std::array<Id, 6>;
using Origin = std::array<Id, 8>;
constexpr Id pass = std::numeric_limits<Id>::max();
constexpr Six blank{pass, pass, pass, pass, pass, pass};

static_assert(std::endian::native == std::endian::little);
inline void need(bool ok, std::string_view why) {
  if (!ok)
    throw std::runtime_error(std::string(why));
}

template <typename T> class Table {
  std::span<const T> data;

public:
  explicit Table(const Path &file) {
    const auto bytes = std::filesystem::file_size(file);
    need(bytes % sizeof(T) == 0, "Partial record in binary table");
    if (!bytes)
      return;
    int fd = ::open(file.c_str(), O_RDONLY);
    if (fd < 0)
      throw std::runtime_error("Could not open " + file.string());
    auto raw = ::mmap(nullptr, bytes, PROT_READ, MAP_PRIVATE, fd, 0);
    ::close(fd);
    if (raw == MAP_FAILED)
      throw std::runtime_error("Could not map " + file.string());
    data = std::span(static_cast<const T *>(raw), bytes / sizeof(T));
  }
  Table(const Table &) = delete;
  Table &operator=(const Table &) = delete;
  ~Table() {
    if (!data.empty())
      ::munmap(const_cast<T *>(data.data()), data.size_bytes());
  }
  auto view() const { return data; }
  auto size() const { return data.size(); }
  const T &operator[](size_t i) const {
    need(i < size(), "Table index out of bounds");
    return data[i];
  }
};

class Write {
  std::ofstream out;

public:
  explicit Write(Path file) : out(file, std::ios::binary) {
    out.exceptions(std::ios::badbit | std::ios::failbit);
  }
  template <typename T> void add(const T &row) {
    static_assert(std::is_trivially_copyable_v<T>);
    out.write(reinterpret_cast<const char *>(&row), sizeof(T));
  }
  void finish() { out.close(); }
};

struct Paths {
  Path root;
  std::string split;
  bool small;
  Path output;
  Path base() const { return small ? root / "prose" / "pilot" : root; }
  Path training() const { return base() / "links" / "index"; }
  Path targets() const { return base() / "prose" / split; }
  Path file(std::string_view dir, const std::string &key) const {
    if (small && (dir == "opening" || dir == "history" || dir == "joint"))
      return root / "prose" / dir / "pilot" / (split + "." + key);
    return base() / "prose" / dir / (split + "." + key);
  }
  Path strong(bool whole) const {
    return file("literal", std::string(small ? "short_" : "strong_") +
                               (whole ? "six" : "next"));
  }
};

inline Paths arguments(int n, char **args) {
  need(n == 5, "Usage: PROGRAM root split pilot-or-full work");
  auto scale = std::string_view(args[3]);
  need(scale == "pilot" || scale == "full", "Invalid scale");
  Paths p{args[1], args[2], scale == "pilot", args[4]};
  need(p.split == "dev" || (p.split == "test" && !p.small), "Invalid split");
  return p;
}

enum Writer : std::uint8_t {
  one,
  strong,
  confirmed,
  history,
  opening,
  rest,
  agreement,
  joint,
  both,
  writers
};
constexpr std::array names{"one",       "strong",  "confirmed",
                           "history",   "opening", "rest",
                           "agreement", "joint",   "both"};
struct Receipt {
  Id id;
  Six reply;
};
struct NovelReply {
  Id n, row, page;
  Writer method;
  std::uint8_t exact, clear, reserved;
  Six reply;
};
static_assert(sizeof(NovelReply) == 40);

struct Route {
  std::uint16_t eligible;
  Writer source, other;
};
using Routes = std::array<Route, 2>;
static_assert(sizeof(Receipt) == 28 && sizeof(Routes) == 8);

inline bool valid(const Six &s, Id limit) {
  if (s == blank)
    return true;
  bool end = false;
  for (Id w : s) {
    if (w >= limit || (w && end))
      return false;
    end |= !w;
  }
  return true;
}
class Ledger {
  Table<Receipt> rows;
  size_t i = 0;

public:
  explicit Ledger(const Path &file) : rows(file) {}
  std::optional<Six> get(Id cut, Id limit) {
    if (i == rows.size())
      return {};
    const auto &r = rows[i];
    need(r.id >= cut, "Out-of-order or duplicate decision");
    if (r.id > cut)
      return {};
    ++i;
    need(valid(r.reply, limit), "Invalid ID, End or abstention");
    return r.reply;
  }
  Six resolve(Id cut, Id limit, const Six &fallback) {
    return get(cut, limit).value_or(fallback);
  }
  void finish() const { need(i == rows.size(), "Unconsumed decisions"); }
};

inline Six after(Words words, Id p) {
  if (!p)
    return blank;
  need(p < words.size() && words[p], "Invalid origin");
  Six a{};
  for (auto &x : a) {
    need(++p < words.size(), "Missing End");
    x = words[p];
    if (!x)
      break;
  }
  return a;
}

struct Input {
  Table<Id> train, text, pages;
  Table<std::uint8_t> letters;
  Table<Origin> one_record;
  explicit Input(const Paths &p)
      : train(p.training() / "text"), text(p.targets() / "text"),
        pages(p.targets() / "pages"), letters(p.targets() / "letters"),
        one_record(p.file("literal", "one")) {
    need(text.size() == 2 + pages.size() + one_record.size() &&
             text.size() < pass && letters.size() < pass,
         "Invalid sizes");
    for (auto w : {train.view(), text.view()})
      need(w.size() > 2 && !w[0] && !w[1] && !w.back(), "Missing separators");
  }
  Id limit() const { return static_cast<Id>(letters.size()); }
};
} // namespace audit
