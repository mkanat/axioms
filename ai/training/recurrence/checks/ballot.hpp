#pragma once
#include "ledger.hpp"

using Reply = array<int, 6>;
struct Candidate {
  Reply answer;
  int position;
  auto operator<=>(const Candidate &) const = default;
};
Reply complete(const Ledger &data, int site, int w) {
  auto s = data.sites[site];
  Row d = data.row(s.r).subspan(s.q);
  Reply out = {};
  int used = 0;
  for (int i = 0; i < (int)d.size() && used < 6;) {
    if (i == s.h && w) {
      // Distinct negative values label positions in X until printing.
      for (int j = 1; j <= w && used < 6; j++)
        out[used++] = -j;
      i += s.w;
    } else
      out[used++] = d[i++];
  }
  return out;
}

struct Vote {
  int count, first;
  bool tied;
};
Vote elect(span<const Candidate> block, int position = -1) {
  size_t most = 0, first = 0;
  int witness = -1;
  int ties = 0;
  for (size_t start = 0; start < block.size();) {
    auto &a = block[start].answer;
    size_t end = start;
    int earliest = block[start].position;
    while (end < block.size()) {
      auto &b = block[end].answer;
      if (position < 0 ? a != b : a[position] != b[position])
        break;
      earliest = min(earliest, block[end++].position);
    }
    size_t k = end - start;
    if (k > most) {
      most = k;
      witness = earliest;
      first = start;
      ties = 1;
    } else if (k == most) {
      ties++;
      if (earliest < witness) {
        first = start;
        witness = earliest;
      }
    }
    start = end;
  }
  if (position < 0 || position == 5 || block.size() == 1)
    return {(int)most, witness, ties > 1};
  auto below = elect(block.subspan(first, most), position + 1);
  below.tied |= ties > 1;
  return below;
}
string render(Row prompt, Reply answer) {
  string text;
  for (int v : answer) {
    if (!text.empty())
      text += ' ';
    text += to_string(v < 0 ? prompt[-v - 1] : v);
    if (!v)
      break;
  }
  return text;
}
