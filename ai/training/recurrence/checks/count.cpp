// Traverse the whole training text backwards. Track the next exact occurrence
// of each possible X. Check each retained site in reverse and reconstruct the
// list of admitted frames from all returning Xs, including rejected frames.
#include "ledger.hpp"
#include <unordered_map>

// Given the verified counts, strict ordering proves that each real position
// occurs exactly once in the lookup table used by the suffix checks.
void verify_positions(const Ledger &index, Row bounds, const string &root) {
  const auto &text = index.words;
  auto positions = load_file<int>(root + "/index/positions");
  if (positions.size() != (size_t)bounds.back())
    throw runtime_error("Invalid occurrence count");
  for (int w = 1; w + 1 < (int)bounds.size(); w++) {
    array<int, 3> previous = {-1, -1, -1};
    for (int i = bounds[w]; i < bounds[w + 1]; i++) {
      int pos = positions[i];
      if (pos < 2 || pos >= (int)text.size() || text[pos] != w)
        throw runtime_error("Invalid position");
      array<int, 3> key = {text[pos - 1], text[pos - 1] ? text[pos - 2] : 0,
                           pos};
      if (key <= previous)
        throw runtime_error("Invalid order");
      previous = key;
    }
  }
  cout << positions.size() << " verified positions" << endl;
}

struct Signature {
  size_t operator()(const Key &k) const {
    size_t h = 0;
    for (auto v : k)
      h ^= hash<int>{}(v) + 0x9e3779b9 + (h << 6) + (h >> 2);
    return h;
  }
};
struct Positive {
  Key key;
  int r, w;
};
void verify_keys(const Ledger &index, vector<Positive> &positives) {
  sort(positives.begin(), positives.end(),
       [](auto &a, auto &b) { return a.key < b.key; });
  size_t frame = 0;
  int marginal = 0;
  for (auto begin = positives.cbegin(); begin != positives.cend();) {
    auto end = begin;
    Support support;
    while (end != positives.cend() && end->key == begin->key) {
      support.add(end->r, index.x(end->r, end->w));
      ++end;
    }
    if (support.enough()) {
      const Frame &kept = index.frames.at(frame++);
      if (kept.key != begin->key || kept.repeated != support.n)
        throw runtime_error("Bad discovery at frame " + to_string(frame - 1));
      if (support.marginal_only()) {
        ++marginal;
        cout << "Marginal only frame " << frame - 1 << ", row/width";
        for (auto site = begin; site != end; site++)
          cout << ' ' << site->r << '/' << site->w;
        cout << '\n';
      }
    }
    begin = end;
  }
  if (frame != index.frames.size())
    throw runtime_error("Too many retained frames");
  cout << positives.size() << " repeats, " << frame << " retained frames, "
       << marginal << " with no mutually distinct triple\n";
}

int main(int argc, char **argv) {
  if (argc != 3)
    throw runtime_error("Expected lead and study directories");
  string src = argv[1], base = argv[2];
  Ledger index(src, base);
  auto alpha = load_file<unsigned char>(base + "/characters");
  auto freq = load_file<int>(src + "/index/counts");
  verify_positions(index, freq, src);
  unordered_map<Key, int, Signature> cursor;
  for (auto &f : index.frames)
    cursor.emplace(f.key, f.offset + f.n);
  long long attempts = 0;
  int repeats = 0;
  vector<Positive> positives;
  for (int r = (int)index.starts.size() - 2; r >= 0; r--) {
    Row a = index.row(r);
    int n = (int)a.size();
    if (n < 6 || !alpha[a[0]])
      continue;
    vector<int> widths;
    for (int w = min(n - 5, 5); w > 0; w--) {
      Row x = a.first(w);
      if (alpha[x.back()] && any_of(x.begin(), x.end(), [&](int k) {
            return alpha[k] && freq[k + 1] - freq[k] < 100000;
          }))
        widths.push_back(w);
    }
    array<int, 6> next;
    next.fill(n + 6);
    for (int q = n; q >= 6; q--) {
      for (int i = 0; i < 5 && q + i < n && a[q + i] == a[i]; i++)
        next[i + 1] = q;
      for (auto w : widths) {
        if (w > q - 5)
          continue;
        attempts++;
        int step = min(6, next[w] - q);
        Key k = {a[w], a[w + 1], a[q - 3], a[q - 2], a[q - 1]};
        if (step < 6)
          positives.push_back({k, r, w});
        auto it = cursor.find(k);
        if (it == cursor.end())
          continue;
        if (index.sites.at(--it->second) != Site{r, q, w, step})
          throw runtime_error("Bad site at row " + to_string(r) + ", cut " +
                              to_string(q) + ", width " + to_string(w));
        repeats += step < 6;
      }
    }
  }
  for (auto &f : index.frames)
    if (cursor.at(f.key) != f.offset)
      throw runtime_error("Extra sites");
  cout << attempts << " eligible sites, " << index.sites.size() << " retained, "
       << repeats << " retained repeats" << endl;
  verify_keys(index, positives);
}
