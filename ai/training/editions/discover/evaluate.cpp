// Evaluation alone can read the addresses. The writers have supplied every
// numerator and denominator by this point, including all ties and abstentions.
#include "passage.hpp"

namespace {
struct Fraction {
  int n = 0, d = 1;
};

int64_t difference(Fraction x, Fraction y) {
  return int64_t(x.n) * y.d - int64_t(y.n) * x.d;
}

struct Position {
  int ahead = 0, equal = 0;
  void visit(int64_t distance) {
    ahead += distance > 0;
    equal += !distance;
  }
};

struct Reference {
  Words answer, chapter, alternative;

  explicit Reference(const std::string &path) {
    std::ifstream f(path);
    int i, j, block, swap;
    while (f >> i >> j >> block >> swap) {
      if (i != size_of(answer))
        throw std::runtime_error("Disordered questions");
      answer.push_back(j);
      chapter.resize(std::max(size_of(chapter), j + 1));
      chapter.at(j) = block;
      alternative.push_back(swap);
    }
    if (!f.eof() || answer.empty() || answer.size() != chapter.size() ||
        separate(answer).size() != answer.size())
      throw std::runtime_error("Unpaired references");
  }

  void count(const std::string &name) const {
    int n = size_of(answer);
    std::ifstream den(name + ".den"), f(name + ".bin", std::ios::binary);
    std::ofstream out(name + ".ranks");
    Words a(n), b(n);
    for (int &x : a)
      den >> x;
    for (int &x : b)
      den >> x;
    if (!den)
      throw std::runtime_error("Missing totals");
    std::vector<uint16_t> row(n);
    for (int i = 0; i < n; i++) {
      f.read(reinterpret_cast<char *>(row.data()), n * sizeof(uint16_t));
      if (!f)
        throw std::runtime_error("Missing comparison");
      auto value = [&](int j) {
        if (row[j] > std::min(a[i], b[j]))
          throw std::runtime_error("A position was counted twice");
        return Fraction{row[j], std::max(1, a[i] + b[j])};
      };
      int id = answer[i];
      auto gold = value(id);
      Position whole, near;
      Best best;
      for (int j = 0; j < n; j++) {
        auto seen = value(j);
        auto delta = difference(seen, gold);
        whole.visit(delta);
        if (chapter[id] == chapter[j])
          near.visit(delta);
        best.offer(j, seen.n, seen.d);
      }
      Fraction rival;
      if (alternative[i] >= 0)
        rival = value(answer.at(alternative[i]));
      out << i << '\t' << id << '\t' << gold.n << '\t' << gold.d << '\t'
          << best.id << '\t' << best.num << '\t' << best.den << '\t'
          << whole.ahead << '\t' << whole.equal << '\t' << near.ahead << '\t'
          << near.equal << '\t' << rival.n << '\t' << rival.d << '\n';
    }
    int extra;
    if (f.peek() != EOF || den >> extra || !out)
      throw std::runtime_error("Unexpected size");
  }
};
} // namespace

int main(int argc, char **argv) {
  if (argc < 3)
    throw std::runtime_error("Expected references and comparisons");
  Reference ref(argv[1]);
  for (int i = 2; i < argc; i++)
    ref.count(argv[i]);
}
