// A choice is a tied Mass drawn from every training witness of One's ending.
// The author supplies neither candidates nor a desired continuation length.
#pragma once
#include "../../position.hpp"
#include <array>
#include <vector>

namespace shapes {
using namespace prose;
using Wide = uint64_t;
constexpr Id length = 5;
constexpr Id pairs = length * (length - 1) / 2;
constexpr Id cap = 256;

inline bool sample(Id page, bool pilot) {
  // One eighth of whole articles by ordinal. Every cut on a sampled page
  // enters the evaluation, even if ineligible or unsupported.
  return pilot || ((Wide(page) * 11400714819323198485ULL) >> 61) == 0;
}

using Opening = std::array<Id, length>;
struct Frame {
  Id request;
  Id begin;
  Id n;
  Opening visible;
};

struct Alternative {
  Id mass;
  Id witness; // position of last matched training token for later columns
};

struct Key {
  Id a, b, y; // b == 0 for two-position questions. y can be End.
  auto operator<=>(const Key &) const = default;
};

struct Support {
  std::array<Id, length> single{};
  std::array<Id, pairs> joint{};
};

static_assert(sizeof(Frame) == 32 && sizeof(Alternative) == 8);
static_assert(sizeof(Key) == 12 && sizeof(Support) == 60);

// Each j is the separation of a and b in their original paragraph.
inline Id shape(Id d, Id j) { return (d - 1) * (d - 2) / 2 + j - 1; }

template <class Visit> void ask(const Opening &visible, Id y, Visit visit) {
  for (Id d = 1; d <= length; ++d) {
    auto a = visible[length - d];
    visit(Key{a, 0, y}, d - 1);
    for (Id j = 1; j < d; ++j)
      visit(Key{a, visible[length - d + j], y}, shape(d, j));
  }
}

struct Requests {
  File<Frame> frames;
  File<Alternative> options;
  explicit Requests(const Path &directory)
      : frames(directory / "frames"), options(directory / "options") {
    Id begin = 0, last = missing;
    for (const auto &f : frames.view()) {
      if ((last != missing && f.request <= last) || f.begin != begin ||
          f.n < 2 || f.n > cap ||
          std::ranges::find(f.visible, 0) != f.visible.end())
        throw std::runtime_error("Invalid choice");
      begin += f.n;
      last = f.request;
    }
    require(begin == options.size(), "Wrong number of options");
  }
};
} // namespace shapes
