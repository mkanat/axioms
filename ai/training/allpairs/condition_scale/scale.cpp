// Each token type has a unique absolute ID. Its sign marks eligibility.
// Exact occurrence intersections over at most 16 visible labels.
// A zero halo between paragraphs prevents a shifted posting from crossing rows.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include <tuple>
#include <vector>
using namespace std;

struct Vote {
  struct Entry {
    int level = 0, count = 0, first = 0;
  };
  vector<Entry> counts;
  int level = 0, best = 0, first = 0, word = 0;
  explicit Vote(int n) : counts(n + 1) {}
  void add(int w, int position, int score) {
    if (score < level || !score)
      return;
    if (score > level) {
      level = score;
      best = 0;
    }
    auto &e = counts[w];
    if (e.level != level)
      e = {level, 0, position};
    ++e.count;
    if (e.count > best || (e.count == best && e.first < first)) {
      word = w;
      best = e.count;
      first = e.first;
    }
  }
};

struct Corpus {
  vector<int> text;
  vector<int> docs;
  vector<vector<int>> positions;
  int global;
  Corpus(const char *path, int n, int vocab)
      : text(8), docs(8), positions(vocab + 1) {
    ifstream file(path, ios::binary);
    Vote all(vocab);
    while (n > 0) {
      int doc, length;
      if (!file.read(reinterpret_cast<char *>(&doc), 4) ||
          !file.read(reinterpret_cast<char *>(&length), 4) || length <= 0 ||
          length > n)
        throw runtime_error("invalid row");
      int start = text.size();
      text.resize(start + length + 8);
      docs.resize(text.size(), doc);
      if (!file.read(reinterpret_cast<char *>(&text[start]), 4 * length))
        throw runtime_error("missing row data");
      for (int i = start; i < start + length; i++) {
        int w = text[i];
        positions.at(abs(w)).push_back(i);
        if (w > 0)
          all.add(w, i, 1);
      }
      n -= length;
    }
    global = all.word;
  }
};

struct Group {
  int first = -1;
  int word = 0;
  vector<int> docs;
  void add(int i, int w, const Corpus &c) {
    if (first == -1) {
      first = i;
      word = w;
    }
    if (word != w)
      word = 0;
    else if (docs.empty() || docs.back() != c.docs[i])
      docs.push_back(c.docs[i]);
  }
};

struct Clue {
  int offset;
  const int *next, *end;
};

struct Prompt {
  int id;
  vector<Clue> clues;
  unsigned left = 0, right = 0;
  Prompt(const string &line, const Corpus &c) {
    istringstream row(line);
    row >> id;
    int d, w;
    while (row >> d >> w) {
      if (!d || abs(d) > 8 || clues.size() >= 16)
        throw runtime_error("bad label");
      (d < 0 ? left : right) |= 1u << clues.size();
      const auto &v =
          c.positions[abs(w) < int(c.positions.size()) ? abs(w) : 0];
      clues.push_back({d, v.data(), v.data() + v.size()});
    }
  }
};

int run(unsigned side, unsigned bits) {
  unsigned gap = side & ~bits;
  return popcount(gap ? side & ((gap & -gap) - 1) : side);
}

// Tile the index traversal so shifted postings update cache-resident masks.
// Visit set bits in corpus order, including when the shift crosses tiles.
struct Matches {
  vector<Group> groups;
  vector<uint16_t> pooled;
  int near, many, touched = 0, distinct = 0;
  Matches(const Corpus &c, Prompt q)
      : groups(1u << q.clues.size()), pooled(c.positions.size()) {
    Vote local(pooled.size()), any(pooled.size());
    constexpr int tile = 16384;
    array<uint16_t, tile> masks{};
    array<uint64_t, tile / 64> seen{};
    for (int start = 0; start < int(c.text.size()); start += tile) {
      unsigned bit = 1;
      for (auto &[d, p, end] : q.clues) {
        int limit = start + tile + d;
        while (p != end && *p < limit) {
          int off = *p++ - d - start;
          masks[off] |= bit;
          seen[off / 64] |= uint64_t(1) << (off % 64);
        }
        bit <<= 1;
      }
      for (int j = 0; j < tile / 64; j++) {
        uint64_t word = seen[j];
        seen[j] = 0;
        for (; word; word &= word - 1) {
          int k = j * 64 + countr_zero(word);
          unsigned m = masks[k];
          masks[k] = 0;
          int i = start + k, w = c.text[i];
          if (w <= 0)
            continue;
          ++touched;
          groups[m].add(i, w, c);
          pooled[w] |= m;
          local.add(w, i, run(q.left, m) + run(q.right, m));
          any.add(w, i, popcount(m));
        }
      }
    }
    near = local.word ? local.word : c.global;
    many = any.word ? any.word : c.global;
  }
};

// For each requested subset collect every containing exact-match group.
// Their common bits uniquely identify the selected set of occurrence IDs.
struct Cell {
  unsigned common = ~0u;
  int first = -1, word = 0;
  set<int> docs;
  void merge(unsigned m, const Group &g) {
    common &= m;
    if (first < 0) {
      first = g.first;
      word = g.word;
    }
    first = min(first, g.first);
    if (word != g.word)
      word = 0;
    if (word)
      docs.insert(g.docs.begin(), g.docs.end());
  }
};

bool earlier(unsigned a, unsigned b);

struct Choice {
  int word = 0, docs = 0, first = 0;
  unsigned path = 0;
  auto key() const { return tuple(-docs, popcount(path), first); }
  void consider(Choice c) {
    if (!word || c.key() < key() || (c.key() == key() && earlier(c.path, path)))
      *this = c;
  }
};

// Within a fixed size, prefer the subset containing the first differing bit.
bool earlier(unsigned a, unsigned b) {
  if (popcount(a) != popcount(b))
    return popcount(a) < popcount(b);
  unsigned diff = a ^ b;
  return a & (diff & -diff);
}

string answer(const Corpus &c, const Prompt &q) {
  Matches match(c, q);
  unsigned limit = match.groups.size();
  vector<Cell> cells(limit);
  vector<unsigned> paths(limit);
  for (unsigned m = 1; m < limit; m++) {
    const Group &g = match.groups[m];
    if (g.first < 0)
      continue;
    ++match.distinct;
    for (unsigned s = m; s; s = (s - 1) & m)
      cells[s].merge(m, g);
  }
  for (unsigned s = 1; s < limit; s++)
    if (cells[s].first >= 0) {
      auto &p = paths[cells[s].common];
      if (!p || earlier(s, p))
        p = s;
    }
  int states = 0, widest = 0, pure = 0, admitted = 0;
  Choice one, two, full, loose;
  map<int, int> decisive;
  for (unsigned p : paths)
    if (p) {
      ++states;
      int size = popcount(p);
      widest = max(widest, size);
      auto &cell = cells[p];
      if (!cell.word)
        continue;
      Choice a{cell.word, int(cell.docs.size()), cell.first, p};
      loose.consider(a);
      if (a.docs < 2)
        continue;
      ++pure;
      auto [it, _] = decisive.emplace(a.word, size);
      it->second = min(it->second, size);
      full.consider(a);
      if (size <= 4)
        two.consider(a);
      if (size <= 2)
        one.consider(a);
    }
  if (full.word)
    for (unsigned m : match.pooled)
      admitted += (m & full.path) == full.path;
  ostringstream out;
  out << q.id << ' ' << q.clues.size() << ' ' << match.touched << ' '
      << match.distinct << ' ' << states << ' ' << widest << ' ' << pure << ' '
      << match.near << ' ' << match.many << ' ' << one.word << ' ' << two.word
      << ' ' << full.word << ' ' << loose.word << ' ' << full.docs << ' '
      << full.path << ' ' << admitted;
  for (auto [w, d] : decisive)
    out << ' ' << w << '/' << d;
  return out.str();
}

int main(int argc, char **argv) {
  if (argc != 4)
    return 2;
  Corpus c(argv[1], stoi(argv[2]), stoi(argv[3]));
  vector<Prompt> prompts;
  string line;
  while (getline(cin, line))
    prompts.emplace_back(line, c);
  vector<string> answers(prompts.size());
#pragma omp parallel for schedule(dynamic) num_threads(3)
  for (int i = 0; i < int(prompts.size()); i++) {
    answers[i] = answer(c, prompts[i]);
    if (i % 200 == 0)
      cerr << i << '\n';
  }
  for (const auto &a : answers)
    cout << a << '\n';
}
