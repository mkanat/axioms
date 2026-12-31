// The writing stage emits a score for EVERY pair of passages. No IDs, row
// numbers from the source, paired examples or neighboring rows are available.
#include "passage.hpp"

namespace {
struct SiteAt {
  int index, limit;
};
struct Update {
  SiteAt position;
  int score;
};

void send(std::ostream &f, int n) {
  if (n < 0 || n > 65535)
    throw std::runtime_error("Not a 16-bit count");
  const uint16_t s(n);
  f.write(reinterpret_cast<const char *>(&s), sizeof(s));
}

struct Columns {
  // Keep one initial, zero cell per candidate. A row may be empty.
  std::vector<std::vector<SiteAt>> posting;
  Words end;
  int size = 0;
  Columns(const Rows &b, int k, bool reverse) : posting(k) {
    for (auto &r : b) {
      size++;
      int limit = size + size_of(r);
      for (int j = 0; j < size_of(r); j++)
        posting[r[reverse ? size_of(r) - j - 1 : j]].push_back({size++, limit});
      end.push_back(size - 1);
    }
  }
  void ordered(const Rows &a, const Words &weight, const Links &links,
               std::ostream &out) const {
    Words best(size);
    std::vector<Update> changes;
    for (auto &row : a) {
      std::ranges::fill(best, 0);
      for (int x : row) {
        // Read every origin before changing ANY cell. A single occurrence
        // cannot support more than one position, including through partners.
        changes.clear();
        for (int y : links[x]) {
          int gain = std::min(weight[x], weight[y]);
          for (SiteAt p : posting[y]) {
            int d = best[p.index - 1] + gain;
            if (d > best[p.index])
              changes.push_back({p, d});
          }
        }
        // A later word on either side may also be left unpaired.
        for (auto [p, d] : changes)
          for (int j = p.index; j < p.limit && best[j] < d; j++)
            best[j] = d;
      }
      for (int i : end)
        send(out, best[i]);
    }
  }
};

enum Mode { length, unordered, ordered, reverse };
struct Trial {
  const Text &c;
  std::string src, out;
  const Rows &x, &y;
  Rows u, v, positions;
  Words flat;
  Columns forwards, backwards;

  Trial(const Text &data, std::string input, std::string dest, const Rows &a,
        const Rows &b)
      : c(data), src(input), out(dest), x(a), y(b), positions(c.word.size()),
        flat(c.word.size(), 1), forwards(y, size_of(c.word), false),
        backwards(y, size_of(c.word), true) {
    for (auto &r : x)
      u.push_back(separate(r));
    for (int j = 0; j < size_of(y); j++) {
      v.push_back(separate(y[j]));
      for (int w : v.back())
        positions[w].push_back(j);
    }
  }

  Links links(const std::string &name) const {
    Links l(c.word.size());
    for (int w = 1; w < size_of(l); w++)
      l[w].push_back(w);
    if (name.empty())
      return l;
    std::ifstream f((name == "letters" || name.ends_with("_mass") ? out : src) +
                    name + ".words");
    if (!f)
      throw std::runtime_error("Unknown link file " + name);
    std::string a, b;
    while (f >> a >> b) {
      if (!c.lookup.contains(a) || !c.lookup.contains(b))
        throw std::runtime_error("Unknown spelling");
      l[c.lookup.at(a)].push_back(c.lookup.at(b));
    }
    if (!f.eof())
      throw std::runtime_error("Corrupt links");
    return l;
  }

  void measure(const std::string &label, Mode mode, const Words &weight,
               const std::string &keys = "") const {
    std::ofstream d(out + label + ".den"),
        f(out + label + ".bin", std::ios::binary);
    auto &a = mode == unordered ? u : x;
    auto &b = mode == unordered ? v : y;
    for (auto &r : a)
      d << total(r, weight) << '\n';
    for (auto &r : b)
      d << total(r, weight) << '\n';
    if (mode == length) {
      for (auto &i : x)
        for (auto &j : y)
          send(f, std::min(i.size(), j.size()));
    } else if (mode == unordered) {
      Words scores(y.size());
      for (auto &r : u) {
        std::ranges::fill(scores, 0);
        for (int q : r)
          for (int j : positions[q])
            scores[j] += weight[q];
        for (int n : scores)
          send(f, n);
      }
    } else
      (mode == ordered ? forwards : backwards)
          .ordered(a, weight, links(keys), f);
    d.close();
    f.close();
    if (!d || !f)
      throw std::runtime_error("Incomplete results");
    std::cout << label << std::endl;
  }
};
} // namespace

int main(int argc, char **argv) {
  if (argc < 8)
    throw std::runtime_error("Expected training files, challenge files, link, "
                             "output directories and rules");
  Text c(argv[1], argv[2]);
  auto x = c.read(argv[3]), y = c.read(argv[4]);
  c.finish();
  Trial trial(c, std::string(argv[5]) + "/", std::string(argv[6]) + "/", x, y);
  std::cout << "Size " << x.size() << ' ' << y.size() << std::endl;
  for (int i = 7; i < argc; i++) {
    std::string rule(argv[i]);
    if (rule == "length")
      trial.measure(rule, length, trial.flat);
    else if (rule == "words")
      trial.measure(rule, unordered, trial.flat);
    else if (rule == "narrow")
      trial.measure(rule, unordered, c.weight);
    else if (rule == "order")
      trial.measure(rule, ordered, trial.flat);
    else if (rule == "literal")
      trial.measure(rule, ordered, c.weight);
    else if (rule == "mirror")
      trial.measure(rule, reverse, c.weight);
    else if (rule == "flip")
      trial.measure(rule, reverse, c.weight, "gap_either");
    else if (rule == "reflected")
      trial.measure(rule, reverse, c.weight, "edge");
    else
      trial.measure(rule, ordered, c.weight, rule);
  }
}
