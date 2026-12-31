// For every view and rule, count how often each subset of uses can align to
// a single occurrence of the shared Mass. Each occurrence contributes once.
#include "compare.hpp"

struct Counts {
  Word n[rules][16] = {};
  Columns columns;
  std::vector<Byte> order;
  explicit Counts(const Panel &q, View v) : columns(q, v) {}
  void add(const Row &r) {
    Mask answer = columns.read(r);
    order.push_back(part(answer, near));
    for (int i = 0; i < rules; i++)
      n[i][part(answer, Rule(i))]++;
  }
  // Keep every marginal fixed but separate the two uses by k observations
  // of this W in corpus order. Include both directions, with wraparound.
  void shifted(std::ostream &out, size_t k) const {
    Word pairs[16][16] = {};
    for (size_t i = 0; i < order.size(); ++i) {
      auto a = order[i], b = order[(i + k) % order.size()];
      ++pairs[a][b];
      ++pairs[b][a];
    }
    for (int i = 0; i < uses; ++i)
      for (int j = i + 1; j < uses; ++j) {
        Word total = 0;
        for (int a = 0; a < 16; ++a)
          for (int b = 0; b < 16; ++b)
            if ((a >> i) & (b >> j) & 1)
              total += pairs[a][b];
        out << ' ' << total;
      }
  }
};
int main(int argc, char **argv) {
  if (argc != 3)
    throw std::runtime_error("Expected batch and number of shards");
  std::string path = argv[1];
  auto queries = load(path);
  Stream source(path, std::stoi(argv[2]));
  std::ofstream out(path + ".support");
  for (auto &panel : queries) {
    std::vector<Counts> answers;
    for (auto view : views)
      answers.emplace_back(panel, view);
    Word close = 0, entire = 0;
    source.each_panel(panel[0][radius].frequency, [&](const Row &r) {
      for (auto &a : answers)
        a.add(r);
      auto &c = answers.front().columns;
      if (auto mask = c.identical_at(r, 3)) {
        close |= mask;
        entire |= mask & c.identical_at(r, 6);
      }
    });
    for (auto &a : answers) {
      out << a.columns.common << ' ' << a.columns.supplied << ' ' << close
          << ' ' << entire;
      a.shifted(out, 1);
      a.shifted(out, a.order.size() / 2);
      out << '\n';
      for (int i = 0; i < rules; i++) {
        out << names[i];
        for (Word c : a.n[i])
          out << ' ' << c;
        out << '\n';
      }
    }
  }
  out.close();
  if (!out)
    throw std::runtime_error("Incomplete support file");
}
