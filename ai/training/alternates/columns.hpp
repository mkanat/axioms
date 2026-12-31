#pragma once
#include "groups.hpp"

// Index by unit for looking up all rivals, and by pair for examining its
// occupants. Both views keep the original bit set of observed positions.
struct Place {
  Id group, mask;
};
struct Column {
  Pair words;
  Id start, stop;
};

struct Matrix {
  std::vector<Column> columns;
  std::vector<Member> postings;
  std::vector<std::vector<Place>> profile;

  Matrix(const fs::path &file, size_t units) : profile(units) {
    std::ifstream in(file, std::ios::binary);
    if (!in)
      throw std::runtime_error("Missing columns");
    Header one;
    while (in.read(reinterpret_cast<char *>(&one), sizeof(one))) {
      if (one.n > 32 || one.n < 2)
        throw std::runtime_error("Invalid column");
      Id first = postings.size(), g = columns.size();
      columns.push_back({one.words, first, first + one.n});
      postings.resize(first + one.n);
      if (!in.read(reinterpret_cast<char *>(postings.data() + first),
                   sizeof(Member) * one.n))
        throw std::runtime_error("Truncated column");
      for (Id j = 0; j < one.n; j++) {
        auto m = postings[first + j];
        profile.at(m.unit).push_back({g, m.mask});
      }
    }
    if (!in.eof() || in.gcount())
      throw std::runtime_error("Truncated header");
  }

  std::span<const Member> members(Id g) const {
    auto c = columns[g];
    return std::span(postings).subspan(c.start, c.stop - c.start);
  }
};

struct Spelling {
  Form folded;
  Id letters;
  Text fragments;
};
std::vector<Spelling> comparison(const fs::path &root) {
  std::ifstream in(root / "spelling");
  std::vector<Spelling> result;
  Form w;
  Id length, n;
  while (in >> w[0] >> w[1] >> w[2] >> length >> n) {
    Spelling s{w, length, Text(n)};
    for (auto &x : s.fragments)
      if (!(in >> x))
        throw std::runtime_error("Missing letter run");
    result.push_back(std::move(s));
  }
  if (!in.eof())
    throw std::runtime_error("Missing spellings");
  return result;
}

bool overlap(Form x, Form y) {
  for (auto i : x)
    if (i && std::find(y.begin(), y.end(), i) != y.end())
      return true;
  return false;
}

bool strict(const Spelling &a, const Spelling &b) {
  if (a.letters < 4 || b.letters < 4 || overlap(a.folded, b.folded))
    return false;
  auto &x = a.fragments;
  auto &y = b.fragments;
  size_t i = 0, j = 0;
  while (i < x.size() && j < y.size()) {
    if (x[i] == y[j])
      return false;
    if (x[i] < y[j])
      i++;
    else
      j++;
  }
  return true;
}

constexpr Id slots(auto admits) {
  Id mask = 0;
  for (Id i = 0; i < 4; i++)
    for (Id j = 0; j < 4; j++)
      if (i != j && admits(i, j))
        mask |= 1u << (i * 4 + j);
  return mask;
}
constexpr Id straddle = slots([](Id i, Id j) { return (i < 2) != (j < 2); });
constexpr Id adjacent =
    slots([](Id i, Id j) { return i + j == 3 && (i == 1 || i == 2); });
constexpr Id forward = slots([](Id i, Id j) { return i < j; });
constexpr Id mirror(Id m) {
  Id r = 0;
  for (Id i = 0; i < 16; i++)
    if (m & (1u << i))
      r |= 1u << (15 - i);
  return r;
}

enum Rule {
  Aligned,
  Loose,
  Straddle,
  Adjacent,
  OneSide,
  Order,
  Mirror,
  Narrow,
  Wider,
  Count
};
struct Scores {
  std::array<Id, Count> value = {};
  void add(Id n, Id a, Id b) {
    bool same = a & b;
    value[Wider] += same;
    if (n > 16)
      return;
    value[Aligned] += same;
    ++value[Loose];
    value[Straddle] += bool(a & b & straddle);
    value[Adjacent] += bool(a & b & adjacent);
    value[OneSide] += bool(a & b & ~straddle);
    value[Order] += bool(((a & forward) && (b & forward)) ||
                         ((a & ~forward) && (b & ~forward)));
    value[Mirror] += bool(mirror(a) & b);
    value[Narrow] += n <= 4 && same;
  }
};

Scores compare(const Matrix &matrix, Id a, Id b) {
  auto &x = matrix.profile.at(a);
  auto &y = matrix.profile.at(b);
  Scores s;
  size_t i = 0, j = 0;
  while (i < x.size() && j < y.size()) {
    if (x[i].group < y[j].group)
      i++;
    else if (x[i].group > y[j].group)
      j++;
    else {
      s.add(matrix.members(x[i].group).size(), x[i].mask, y[j].mask);
      i++;
      j++;
    }
  }
  return s;
}
