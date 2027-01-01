// Exact reciprocal unique maxima of witnessed-frame Jaccard for a training
// prefix.
#include <algorithm>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using namespace std;

struct Term {
  string word;
  int count, size;
  int mate = -1, shared = 0, total = 1;
  bool tied = false;

  void compare(int other, int n, int d) {
    const int64_t diff = int64_t(n) * total - int64_t(shared) * d;
    if (diff > 0) {
      mate = other;
      shared = n;
      total = d;
      tied = false;
    } else if (diff == 0) {
      tied = true;
    }
  }
};

int main(int argc, char **argv) {
  if (argc != 2)
    throw runtime_error("Expected the prepared prefix directory");
  const filesystem::path folder = argv[1];
  ifstream terms(folder / "terms.tsv"),
      frames(folder / "frames.bin", ios::binary);
  if (!terms || !frames)
    throw runtime_error("Run mutual.py first");
  vector<Term> words;
  Term item;
  while (terms >> item.word >> item.count >> item.size)
    words.push_back(item);
  const int n = words.size();
  vector<int> order(n), id(n);
  iota(order.begin(), order.end(), 0);
  stable_sort(order.begin(), order.end(),
              [&](int a, int b) { return words[a].size < words[b].size; });
  for (int i = 0; i < n; ++i)
    id[order[i]] = i;

  // Group each distinct frame's owners in ascending set size.
  vector<pair<uint64_t, int>> entries;
  entries.reserve(filesystem::file_size(folder / "frames.bin") /
                  sizeof(uint64_t));
  vector<uint64_t> row;
  for (int w = 0; w < n; ++w) {
    row.resize(words[w].size);
    if (!frames.read(reinterpret_cast<char *>(row.data()),
                     row.size() * sizeof(uint64_t)))
      throw runtime_error("Truncated frame set");
    for (auto key : row)
      entries.emplace_back(key, id[w]);
  }
  if (frames.peek() != EOF || !n)
    throw runtime_error("Check term and frame files");
  cerr << n << " words with at least ten frames, " << entries.size()
       << " entries\n";
  sort(entries.begin(), entries.end());
  vector<int> owners, starts;
  vector<vector<pair<int, int>>> spans(n);
  for (size_t i = 0; i < entries.size(); ++i) {
    if (!i || entries[i].first != entries[i - 1].first)
      starts.push_back(i);
    int w = entries[i].second;
    owners.push_back(w);
    if (words[order[w]].size >= 100 && starts.back() < int(i))
      spans[w].emplace_back(starts.size() - 1, i);
  }
  entries.clear();
  entries.shrink_to_fit();
  // Each unordered pair is visited at the larger row. The Jaccard
  // upper bound min(size)/max(size) makes the lower limit monotone.
  vector<int> overlap(n);
  int lower = 0;
  for (int i = 0; i < n; ++i) {
    auto &a = words[order[i]];
    if (a.size < 100)
      continue;
    while (words[order[lower]].size * 10 < a.size)
      ++lower;
    fill(overlap.begin() + lower, overlap.begin() + i, 0);
    for (auto [group, stop] : spans[i]) {
      int &start = starts[group];
      while (owners[start] < lower)
        ++start;
      for (int p = start; p < stop; ++p)
        ++overlap[owners[p]];
    }
    for (int j = lower; j < i; ++j) {
      auto &b = words[order[j]];
      int shared = overlap[j], total = a.size + b.size - shared;
      if (shared * 10 < total)
        continue;
      a.compare(order[j], shared, total);
      b.compare(order[i], shared, total);
    }
  }
  // The overlap cutoff must not remove a better low-count rival or tie.
  cout << "A\tB\tcount_A\tcount_B\tframes_A\tframes_B\tshared\tunion\n";
  for (int i = 0; i < n; ++i) {
    const auto &a = words[i];
    if (a.tied || a.shared < 100 || a.mate <= i)
      continue;
    const auto &b = words[a.mate];
    if (!b.tied && b.mate == i)
      cout << a.word << '\t' << b.word << '\t' << a.count << '\t' << b.count
           << '\t' << a.size << '\t' << b.size << '\t' << a.shared << '\t'
           << a.total << '\n';
  }
}
