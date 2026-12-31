// Post-study sensitivity of the unique winner to one proposed link at a time.
// Only the evaluator uses the references. No change can affect another query.
#include "passage.hpp"

namespace {
Words links(const Text &c, const std::string &file) {
  Words other(c.word.size());
  std::ifstream f(file);
  std::string a, b;
  while (f >> a >> b) {
    int x = c.lookup.at(a), y = c.lookup.at(b);
    if (x == y || other[x])
      throw std::runtime_error("Expected one new partner per word");
    other[x] = y;
  }
  if (!f.eof())
    throw std::runtime_error("Missing links");
  return other;
}

int score(const Words &a, const Words &b, const Words &weight,
          const Words &other) {
  Words best(b.size() + 1);
  for (int x : a) {
    int diagonal = 0;
    for (int j = 0; j < size_of(b); j++) {
      int old = best[j + 1], y = b[j];
      int changed = std::max(old, best[j]);
      if (x == y || other[x] == y)
        changed = std::max(changed, diagonal + std::min(weight[x], weight[y]));
      best[j + 1] = changed;
      diagonal = old;
    }
  }
  return best.back();
}

void rank(std::ostream &f, const Words &num, const Words &den, int gold) {
  int ahead = 0, equal = 0;
  for (int j = 0; j < size_of(num); j++) {
    int64_t d = int64_t(num[j]) * den[gold] - int64_t(num[gold]) * den[j];
    ahead += d > 0;
    equal += d == 0;
  }
  f << '\t' << ahead << '\t' << equal;
}

Words next(std::istream &f, int count) {
  std::vector<uint16_t> v(count);
  f.read(reinterpret_cast<char *>(v.data()), count * sizeof(uint16_t));
  if (!f)
    throw std::runtime_error("Incomplete score table");
  return {v.begin(), v.end()};
}
} // namespace

int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error("Expected BBE-YLT training and test folders and "
                             "a destination filename");
  auto train = std::string(argv[1]) + "/", test = std::string(argv[2]) + "/";
  Text c(train + "bbe.txt", train + "ylt.txt");
  Rows a = c.read(test + "bbe.txt"), b = c.read(test + "ylt.txt");
  c.finish();
  Words initial = links(c, train + "edge.words");
  Words final = links(c, train + "again.words");
  for (int x = 1; x < size_of(initial); x++)
    if (initial[x] && initial[x] != final[x])
      throw std::runtime_error("The later set lost a link");
  Rows posted(c.word.size());
  Words sizes;
  for (int j = 0; j < size_of(b); j++) {
    for (int y : separate(b[j]))
      posted[y].push_back(j);
    sizes.push_back(total(b[j], c.weight));
  }
  std::ifstream left(test + "edge.bin", std::ios::binary);
  std::ifstream right(test + "again.bin", std::ios::binary);
  std::ifstream key(test + "references");
  std::ofstream out(argv[3]);
  for (int i = 0; i < size_of(a); i++) {
    int query, gold, chapter, rival;
    if (!(key >> query >> gold >> chapter >> rival) || query != i || gold < 0 ||
        gold >= size_of(b))
      throw std::runtime_error("Reference order changed");
    Words before = next(left, size_of(b)), after = next(right, size_of(b));
    int length = total(a[i], c.weight);
    Words den = sizes;
    for (int &d : den)
      d = std::max(1, d + length);
    for (int x : separate(a[i])) {
      if (initial[x] || !final[x])
        continue;
      int y = final[x];
      Words add = before, remove = after;
      initial[x] = y;
      final[x] = 0;
      // These are the only candidates whose score could change.
      for (int j : posted[y]) {
        add[j] = score(a[i], b[j], c.weight, initial);
        remove[j] = score(a[i], b[j], c.weight, final);
        if (add[j] < before[j] || remove[j] > after[j] ||
            add[j] > after[j] || remove[j] < before[j])
          throw std::runtime_error("Violation of nested link permissions");
      }
      initial[x] = 0;
      final[x] = y;
      out << i << '\t' << c.word[x] << '\t' << c.word[y];
      rank(out, before, den, gold);
      rank(out, add, den, gold);
      rank(out, remove, den, gold);
      rank(out, after, den, gold);
      out << '\n';
    }
  }
  out.close();
  if (!out)
    throw std::runtime_error("Incomplete audit");
}
