// A small, reproducible set of actual opening numbers. Nothing from these
// examples is an input to a vote or its selection.
#pragma once
#include "answers.hpp"

namespace books {
struct Samples {
  enum Kind {
    LiteralHit,
    ReturnHit,
    ReturnMiss,
    JointHit,
    JointLoss,
    DistantWin,
    DistantLoss,
    Kinds
  };
  static constexpr std::array<const char *, Kinds> labels{
      "literal_hit", "return_hit",  "return_miss", "joint_hit",
      "joint_loss",  "distant_win", "distant_loss"};
  struct Choice {
    Wide rank = UINT64_MAX;
    Id i = missing, row = missing;
    Method base = One, trial = One;
  };
  std::array<Choice, Kinds> selected{};
  void add(const Input &in, Id i, Id row, const Answers &a, const Tail &target,
           bool train, bool local, bool interior) {
    auto take = [&](Kind k, Method base, Method trial) {
      Wide rank = mix(i);
      if (rank < selected[k].rank)
        selected[k] = {rank, i, row, base, trial};
    };
    auto alpha = [&](Id x) { return x != missing && in.letters[x]; };
    if (std::ranges::count_if(target, alpha) >= 4) {
      if (a[One] == target)
        take(LiteralHit, OneCol, One);
      if (!train && !local && query(a, Return))
        take(a[Return] == target ? ReturnHit : ReturnMiss, One, Return);
      if (!train && local && a[Joint] == target)
        take(JointHit, fallback, Joint);
      if (a[fallback] == target && a[Joint] != target)
        take(JointLoss, fallback, Joint);
    }
    auto c = a[Last100Col][0], j = a[JointCol][0];
    if (interior && c != j && alpha(target[0]) && alpha(c) && alpha(j)) {
      if (target[0] == j)
        take(DistantWin, Last100Col, JointCol);
      if (target[0] == c)
        take(DistantLoss, Last100Col, JointCol);
    }
  }

  void emit(const Input &in, const File<Answers> &sealed, Path path) const {
    std::ofstream out(path);
    out.exceptions(std::ios::badbit | std::ios::failbit);
    out << "kind\tbook\trow\tcut\trequest\tbase\ttrial\tprefix\tbefore\tafter\t"
           "actual\n";
    auto put = [&](View words) {
      out << '\t';
      for (Id k = 0; k < words.size(); ++k) {
        if (k)
          out << ' ';
        out << words[k];
        if (!words[k] || words[k] == missing)
          break;
      }
    };
    for (Id k = 0; k < Kinds; ++k) {
      auto x = selected[k];
      if (x.i == missing)
        continue;
      Id position = x.i + 2 + x.row;
      Id cut = position - in.first(x.row) + 1;
      Id first = x.row;
      while (!in.initial(first))
        --first;
      out << labels[k] << '\t' << in.pages[x.row] << '\t' << x.row - first
          << '\t' << cut << '\t' << x.i << '\t' << names[x.base] << '\t'
          << names[x.trial];
      put(in.row(x.row).first(cut).last(std::min(cut, 12u)));
      put(sealed[x.i][x.base]);
      put(sealed[x.i][x.trial]);
      put(prose::after(in.text, position));
      out << '\n';
    }
    out.close();
  }
};
} // namespace books
