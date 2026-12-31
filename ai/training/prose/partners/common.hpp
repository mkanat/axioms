// Observations and spelling IDs follow ../files.md. Only training text can
// contribute to any count. A position of zero in a sample denotes no witness.
#pragma once

#include "../literal/tables.hpp"
#include <array>
#include <bit>
#include <iostream>
#include <limits>

namespace partners {
using literal::Id;
using literal::Map;
using literal::Path;
using literal::Reply;
using literal::View;
using literal::Wide;

using Byte = std::uint8_t;
using Words = std::array<Id, 6>;
constexpr Id invalid = std::numeric_limits<Id>::max();
constexpr Id sample = 32;
constexpr Id rare_min = 4;
constexpr Id rare_stop = 4096;
constexpr Id folds = 2;

struct Layout {
  Path train, prose, work;
  explicit Layout(const Path &base)
      : train(base / "links" / "index"), prose(base / "prose"),
        work(prose / "partners") {
    std::filesystem::create_directories(work);
  }
};

inline void require(bool ok, const std::string &message) {
  if (!ok)
    throw std::runtime_error(message);
}

template <class T> void emit(std::ostream &out, const T &value) {
  static_assert(std::is_trivially_copyable_v<T>);
  out.write(reinterpret_cast<const char *>(&value), sizeof(T));
}

template <class T> bool consume(std::istream &in, T &value) {
  static_assert(std::is_trivially_copyable_v<T>);
  in.read(reinterpret_cast<char *>(&value), sizeof(T));
  if (in)
    return true;
  require(in.eof() && !in.gcount(), "Truncated data");
  return false;
}

template <class T> void save(const Path &path, const std::vector<T> &table) {
  static_assert(std::is_trivially_copyable_v<T>);
  std::ofstream file(path, std::ios::binary);
  file.write(reinterpret_cast<const char *>(table.data()),
             table.size() * sizeof(T));
  file.close();
  require(bool(file), "Cannot write " + path.string());
}

struct Frequencies {
  Map<Id> bounds;
  Map<Byte> letters;
  explicit Frequencies(const Layout &data)
      : bounds(data.train / "counts"),
        letters(data.prose / "train" / "letters") {
    require(bounds.n == letters.n + 1 && !letters.data()[0], "Bad vocabulary");
  }
  Id words() const { return letters.n; }
  Id count(Id x) const {
    return x < words() ? bounds.data()[x + 1] - bounds.data()[x] : 0;
  }
  bool eligible(Id x) const {
    return count(x) >= rare_min && letters.data()[x];
  }
  bool rare(Id x) const { return eligible(x) && count(x) < rare_stop; }
};

struct Observation {
  Id position;
  // Immediate and next left, immediate and next right. Zero always means the
  // nearby boundary, never a token in another paragraph. See same() in
  // compare.hpp.
  Id left, far_left, right, far_right;
};
static_assert(sizeof(Observation) == 20);

struct Request {
  Id number, x, left, width, sites;
  Reply one, three;
};

// Training witnesses include y and the six tokens immediately after it.
// They contain no part of the hidden reference.
struct Donor {
  Id position, page, y;
  Words words;
};
static_assert(sizeof(Donor) == 36);

struct Prompt {
  Request cut;
  // One occurrence, three pages. Within each, whole then by column.
  std::array<Words, 4> direct;
};

struct Panel {
  Prompt prompt;
  std::vector<Donor> donors;
  bool next(std::istream &in) {
    if (!consume(in, prompt))
      return false;
    require(prompt.cut.sites >= 3 && prompt.cut.sites <= 256,
            "Bad donor count");
    donors.resize(prompt.cut.sites);
    in.read(reinterpret_cast<char *>(donors.data()),
            donors.size() * sizeof(Donor));
    require(bool(in), "Truncated donor panel");
    return true;
  }
};

// All first followers of every rare training word. The offsets span the
// shared vocabulary even for words that supplied no observations.
struct Followers {
  Map<Id> offsets, values;
  explicit Followers(const Layout &data)
      : offsets(data.work / "next.starts"), values(data.work / "next.words") {
    require(offsets.n && offsets.data().back() == values.n, "Bad +1 columns");
  }
  View all(Id x) const {
    Id a = offsets.data()[x];
    return values.data().subspan(a, offsets.data()[x + 1] - a);
  }
  Id count(Id x, Id y) const {
    auto v = all(x);
    auto [a, b] = std::equal_range(v.begin(), v.end(), y);
    return b - a;
  }
};
} // namespace partners
