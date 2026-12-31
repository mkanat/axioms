// Compute one exact initial run per recorded prefix. No later sentence or
// decision is used after a mismatch. All arguments here are for scoring.
#pragma once
#include "../prior.hpp"
#include <vector>

namespace chains {
using namespace prose;
enum Method : Id {
  one,
  strong,
  article,
  guarded,
  unified,
  additional,
  methods
};
constexpr std::array names{"one",     "strong",   "history",
                           "guarded", "combined", "corroborate"};
constexpr std::array voices{"whole", "column"};
constexpr std::array strides{1u, 6u};
constexpr Id options = methods * 2, modes = options * 2;
constexpr Id writer(Id m, Id column) { return 2 * m + column; }
constexpr Id mode(Id m, Id column, Id block) {
  return 2 * writer(m, column) + block;
}
constexpr Id step(Id which) { return strides[which % 2]; }
inline std::string title(Id which) {
  return std::string(names[which / 4]) + "_" + voices[which / 2 % 2] + "_" +
         std::to_string(step(which));
}
using Answers = std::array<Reply, options>;
enum Reason : Id { wrong, early, late, pass, exact, reasons };
struct Run {
  Id real;
  Reason reason;
};
using Runs = std::array<Run, modes>;

// The request at 'cut' has already seen row[cut]. End is just past row.back().
// A tail can only be read on the branch where the new opening is identical.
inline Run follow(Span row, Id cut, const Reply &a, Id stride,
                  const std::vector<Runs> &later, Id then) {
  if (a[0] == missing)
    return {0, pass};
  for (Id k = 0; k < stride; ++k) {
    Id p = cut + 1 + k;
    if (p == row.size())
      return {k, a[k] ? late : exact};
    if (!a[k])
      return {k, early};
    if (a[k] != row[p])
      return {k, wrong};
  }
  auto next = later[cut + stride][then];
  return {stride + next.real, next.reason};
}

inline void measure(Span row, const std::vector<Answers> &answers,
                    std::vector<Runs> &runs, Id total) {
  runs.resize(row.size());
  for (Id i = row.size(); i-- > 0;)
    for (Id j = 0; j < total; ++j)
      runs[i][j] = follow(row, i, answers[i][j / 2], step(j), runs, j);
}

// Independent forward calculation. Compare one Mass at a time, relaunching
// when the current block has been used up. No score from another cut is used.
inline Run direct(Span row, const std::vector<Answers> &answers, Id start,
                  Id j) {
  Id k = 0;
  for (Id i = start; i < row.size();) {
    auto &a = answers[i][j / 2];
    for (Id d = 0; d < step(j); ++d) {
      Id expected = ++i == row.size() ? 0 : row[i];
      if (a[d] == missing)
        return {k, pass};
      if (!a[d])
        return {k, expected ? early : exact};
      if (!expected)
        return {k, late};
      if (a[d] != expected)
        return {k, wrong};
      ++k;
    }
  }
  throw std::runtime_error("Incomplete forward check");
}

inline void verify(Span row, const std::vector<Answers> &answers,
                   const std::vector<Runs> &runs, Id total) {
  for (Id i = 0; i < row.size(); ++i)
    for (Id j = 0; j < total; ++j) {
      auto a = direct(row, answers, i, j), b = runs[i][j];
      if (a.real != b.real || a.reason != b.reason)
        throw std::runtime_error("Backward and forward runs disagree");
    }
}
} // namespace chains
