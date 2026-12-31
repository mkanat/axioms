// Certify a row by its endpoints at the greatest remaining distance.
// The source is an index for looking up whether a relative pair count is
// positive.
#include "../recover/rows.hpp"

struct Occ {
  Id start, pos, length;
};

int main(int argc, char **argv) {
  if (argc != 2)
    return 2;
  Bag b(argv[1], false);
  std::vector<Ids> lengths;
  for (auto i : b.live()) {
    auto n = b.rows[i].width;
    if (lengths.size() <= n)
      lengths.resize(n + 1);
    lengths[n].push_back(i);
  }
  std::vector<std::vector<Occ>> index(b.vocab + 1);
  Ids seen(b.vocab + 1);
  // Check in ascending order for efficient indexing. The deduction runs
  // backwards. At length n the index contains exactly the rows of length <= n.
  for (Id n = 1; n < lengths.size(); ++n) {
    for (auto id : lengths[n]) {
      auto start = b.rows[id].start;
      for (Id j = 0; j < n; ++j)
        index[b.text[start + j]].push_back({start, j, n});
    }
    if (n < 3)
      continue;
    for (auto id : lengths[n]) {
      const Id *w = b.text.data() + b.rows[id].start;
      Ids fixed{0, n - 1}, pending;
      for (Id j = 1; j + 1 < n; ++j)
        pending.push_back(j);
      while (!pending.empty()) {
        auto old = fixed.size();
        std::erase_if(pending, [&](Id j) {
          Ids values;
          for (auto k : fixed) {
            for (auto [start, pos, len] : index[w[k]]) {
              if (pos + j < k || pos + j >= len + k)
                continue;
              auto v = b.text[start + pos + j - k];
              if (k == 0 && !seen[v]) {
                values.push_back(v);
                seen[v] = 1;
              } else if (k != 0 && seen[v])
                seen[v] = 2;
            }
            if (k != 0)
              std::erase_if(values, [&](Id v) {
                bool drop = seen[v] != 2;
                seen[v] = drop ? 0 : 1;
                return drop;
              });
            if (values.size() == 1)
              break;
          }
          if (!seen[w[j]])
            throw std::logic_error("Missing source candidate");
          for (auto v : values)
            seen[v] = 0;
          if (values.size() != 1)
            return false;
          fixed.push_back(j);
          return true;
        });
        if (old == fixed.size()) {
          std::cout << "unresolved " << n << '\n';
          return 0;
        }
      }
    }
  }
  std::cout << "forced\n";
}
