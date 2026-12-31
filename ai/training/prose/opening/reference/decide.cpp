// Compare two observed roles A and B against C. No editorial label or
// continuation is consulted. The two-sided view is for the label question only.
#include "contexts.hpp"

namespace reference {
constexpr std::array<const char *, 4> names{"signed", "reversed", "far",
                                            "once"};
enum Mode { Aligned, Reversed, Far, Once };

struct Evidence {
  Id constraints = 0;
  std::vector<Id> alternatives;
};

struct Fraction {
  uint64_t hit = 0;
  uint64_t either = 1;
};
int compare(Fraction a, Fraction b) {
  uint64_t x = a.hit * b.either, y = b.hit * a.either;
  return x > y ? -1 : x < y ? 1 : 0;
}
Fraction overlap(Id n, Id m, Id hit) {
  return {hit, std::max(1u, n + m - hit)};
}

class Matrix {
  File<Cell> header;
  File<Id> data;

public:
  explicit Matrix(const Path &work)
      : header(work / "columns"), data(work / "alternatives") {
    uint64_t total = 0;
    Id previous = 0;
    for (auto &cell : header.view()) {
      require(cell.key > previous && cell.start == total &&
                  cell.three <= cell.total,
              "Invalid mobility matrix");
      previous = cell.key;
      total += cell.total;
    }
    require(total == data.size(), "Incomplete mobility matrix");
  }
  Span column(Id key, Mode mode) const {
    auto cells = header.view();
    auto it = std::lower_bound(cells.begin(), cells.end(), key,
                               [](const Cell &c, Id k) { return c.key < k; });
    require(it != cells.end() && it->key == key, "Column unavailable");
    return data.view().subspan(it->start, mode == Once ? it->total : it->three);
  }
};

// Keep all possible Z with maximal positive support. Each visible signed
// position is a separate vote even for a repeated spelling.
class Inference {
  const Questions &q;
  const Matrix &matrix;
  std::vector<uint8_t> counts, membership;
  std::vector<Id> touched;
  std::array<Evidence, 3> sets;

  void infer(const Context &c, Mode mode, Evidence &e) {
    e.constraints = 0;
    e.alternatives.clear();
    touched.clear();
    q.cues(c, [&](Id u, int h) {
      if (mode == Far && std::abs(h) == 1)
        return;
      for (Id z : matrix.column(code(u, mode == Reversed ? -h : h), mode)) {
        if (z == c.center())
          continue;
        auto &n = counts[z];
        if (!n)
          touched.push_back(z);
        ++n;
        if (n > e.constraints)
          e.constraints = n;
      }
    });
    for (Id z : touched) {
      if (counts[z] == e.constraints)
        e.alternatives.push_back(z);
      counts[z] = 0;
    }
  }

public:
  Inference(const Questions &questions, const Matrix &m)
      : q(questions), matrix(m), counts(q.allowed.size()),
        membership(q.allowed.size()) {}

  void write(const Triple &t, Mode mode, std::ostream &out) {
    for (Id i = 0; i < 3; ++i)
      infer(t[i], mode, sets[i]);
    for (Id i = 0; i < 2; ++i)
      for (Id z : sets[i].alternatives)
        membership[z] |= 1 << i;
    std::array<Id, 2> common{}, first{};
    for (Id z : sets[2].alternatives)
      for (Id i = 0; i < 2; ++i)
        if (membership[z] & (1 << i)) {
          if (!common[i])
            first[i] = z;
          ++common[i];
        }
    for (Id i = 0; i < 2; ++i)
      for (Id z : sets[i].alternatives)
        membership[z] = 0;
    Id n = sets[2].alternatives.size();
    auto a = overlap(sets[0].alternatives.size(), n, common[0]);
    auto b = overlap(sets[1].alternatives.size(), n, common[1]);
    out << " " << compare(a, b);
    for (const auto &e : sets)
      out << " " << e.constraints << " " << e.alternatives.size();
    out << " " << common[0] << " " << common[1] << " " << first[0] << " "
        << first[1];
  }
};

struct Agreement {
  Id near = 0, run = 0, same = 0;
};

Agreement compare_words(const Context &a, const Context &c, bool both) {
  Agreement s;
  for (int sign : {-1, 1}) {
    if (!both && sign == 1)
      break;
    bool contiguous = true;
    for (int d = 1; d <= radius; ++d) {
      int h = d * sign;
      bool equal = c[h] && a[h] == c[h];
      contiguous = contiguous && equal;
      s.same += equal;
      s.run += contiguous;
      s.near += equal && d == 1;
    }
  }
  return s;
}

using Words = std::vector<Id>;
Words cue_set(const Questions &q, const Context &c) {
  Words u;
  q.cues(c, [&](Id z, int) { u.push_back(z); });
  std::sort(u.begin(), u.end());
  u.resize(std::unique(u.begin(), u.end()) - u.begin());
  return u;
}
Fraction common(const Words &a, const Words &c) {
  Id n = 0;
  for (Id u : a)
    n += std::binary_search(c.begin(), c.end(), u);
  return overlap(a.size(), c.size(), n);
}

void literal(const Questions &q, const Triple &t, bool both,
             std::ostream &out) {
  bool observed = std::all_of(t.begin(), t.end(), [&](const Context &c) {
    return c[-1] && (!both || c[1]);
  });
  auto a = compare_words(t[0], t[2], both), b = compare_words(t[1], t[2], both);
  auto x = cue_set(q, t[0]), y = cue_set(q, t[1]), z = cue_set(q, t[2]);
  auto ac = common(x, z), bc = common(y, z);
  out << observed << " " << a.near << " " << b.near << " " << a.run << " "
      << b.run << " " << a.same << " " << b.same << " " << x.size() << " "
      << y.size() << " " << z.size() << " " << ac.hit << " " << bc.hit << " "
      << compare(ac, bc);
}

void write(const Questions &q, const Matrix &m, const std::string &view,
           const Path &path) {
  std::ofstream out(path);
  out.exceptions(std::ios::badbit | std::ios::failbit);
  out << "observed near_a near_b run_a run_b same_a same_b cues_a cues_b "
         "cues_c cue_ac cue_bc cues";
  for (auto name : names)
    for (auto suffix : {"", "_n_a", "_a", "_n_b", "_b", "_n_c", "_c", "_ac",
                        "_bc", "_z_ac", "_z_bc"})
      out << " " << name << suffix;
  out << "\n";
  Inference infer(q, m);
  Id n = 0;
  q.each(view, [&](const Triple &t) {
    literal(q, t, view == "both", out);
    for (auto mode : {Aligned, Reversed, Far, Once})
      infer.write(t, mode, out);
    out << "\n";
    if (++n % 20000 == 0)
      std::cerr << "Decisions " << n << "\n";
  });
  out.close();
  std::cout << view << " " << n << "\n";
}
} // namespace reference

int main(int argc, char **argv) {
  using namespace reference;
  require(argc == 6, "Use decide root split folder view output");
  Source s{argv[1], argv[2]};
  Questions q(s, argv[3]);
  Matrix matrix(argv[3]);
  write(q, matrix, argv[4], argv[5]);
}
