// Re-read frozen observations while excluding every page with more than
// one offered spelling. The inputs contain only unordered sets and the
// page masks for each spelling. Neither the anchor nor the answer is known.
#include "../columns.hpp"
#include <bit>
#include <map>
#include <numeric>
#include <random>

using Key = std::pair<Id, Id>;
using Profile = std::map<Key, Id>;

Profile inspect(Examples observations, Form form, Line priority, Total blocked,
                Id limit, const std::vector<uint8_t> &letters) {
  Profile table;
  Id kept = 0;
  for (Id k : priority) {
    if (blocked & (Total(1) << k))
      continue;
    auto words = observations[k].near;
    paired(form, letters, words,
           [&](Pair p, Id mask) { table[{p.x, p.y}] |= mask; });
    for (Id i = 0; i < 4; i++)
      if (letters[words[i]] &&
          std::find(form.begin(), form.end(), words[i]) == form.end())
        table[{words[i], 0}] |= 1u << i;
    if (++kept == limit)
      break;
  }
  if (kept != limit)
    throw std::runtime_error("Missing observation");
  return table;
}

bool rare(const Matrix &table, Key k) {
  auto it = std::lower_bound(
      table.columns.begin(), table.columns.end(), k,
      [](const Column &c, Key v) { return Key{c.words.x, c.words.y} < v; });
  return it != table.columns.end() && it->words.x == k.first &&
         it->words.y == k.second && it->stop - it->start <= 16;
}

struct Count3 {
  Id exact = 0, loose = 0, reversed = 0;
  void add(Id a, Id b, Id reflection) {
    exact += bool(a & b);
    loose++;
    reversed += bool(reflection & b);
  }
  void write(std::ostream &out) const {
    out << ' ' << exact << ' ' << loose << ' ' << reversed;
  }
};

void report(std::ostream &out, const Profile &x, const Profile &y,
            const Matrix &frozen) {
  Count3 alone, all, restricted;
  for (auto &[key, a] : x) {
    auto it = y.find(key);
    if (it == y.end())
      continue;
    Id b = it->second;
    if (!key.second) {
      alone.add(a, b, mirror(a) >> 12);
    } else {
      all.add(a, b, mirror(a));
      if (rare(frozen, key))
        restricted.add(a, b, mirror(a));
    }
  }
  restricted.write(out);
  all.write(out);
  alone.write(out);
}

int main(int argc, char **argv) {
  if (argc != 5)
    throw std::runtime_error(
        "Expected training folder, tasks, output and size");
  fs::path root(argv[1]);
  std::ifstream in(argv[2]);
  auto out = create(argv[3]);
  Id limit = std::stoul(argv[4]);
  Inventory inv(root);
  auto letters = load<uint8_t>(root / "flags");
  Samples sample(root, inv.form.size());
  if (sample.size > 64 || !limit || limit > sample.size)
    throw std::runtime_error("Invalid sample size");
  Matrix frozen(root / "near.groups", inv.form.size());
  std::vector<Text> priority(inv.form.size());
  Id n;
  while (in >> n) {
    if (n < 3 || n > 4)
      throw std::runtime_error("Invalid question");
    Text forms(n);
    std::vector<Total> exclude(n);
    for (Id i = 0; i < n; i++) {
      Id u;
      if (!(in >> u >> exclude[i]) || u >= inv.form.size() ||
          (i && u <= forms[i - 1]) ||
          std::popcount(exclude[i]) + limit > sample.size)
        throw std::runtime_error("Invalid or insufficient observations");
      forms[i] = u;
      if (priority[u].empty()) {
        auto &p = priority[u];
        p.resize(sample.size);
        std::iota(p.begin(), p.end(), 0);
        std::mt19937_64 rng(2027 + u);
        for (Id k = p.size(); k > 1; k--)
          std::swap(p[k - 1], p[rng() % k]);
      }
    }
    out << n;
    for (Id u : forms)
      out << ' ' << u;
    for (bool clean : {false, true}) {
      std::vector<Profile> profiles;
      for (Id i = 0; i < n; i++) {
        Id u = forms[i];
        profiles.push_back(inspect(sample[u], inv.form[u], priority[u],
                                   clean ? exclude[i] : 0, limit, letters));
      }
      for (Id i = 0; i < n; i++)
        for (Id j = i + 1; j < n; j++)
          report(out, profiles[i], profiles[j], frozen);
    }
    out << '\n';
  }
  if (!in.eof())
    throw std::runtime_error("Incomplete question");
  out.close();
}
