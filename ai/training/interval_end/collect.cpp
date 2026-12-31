// Scan only the B index. One origin's positions fit in memory at a time.
// Coordinates point away from the respective edge of a Collection.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <span>
#include <stdexcept>
#include <string>
#include <vector>

using Id = std::uint32_t;
using Words = std::vector<Id>;
using Positions = std::span<const Id>;
constexpr int R = 9;

Words read(const std::string &path) {
  std::ifstream in(path, std::ios::binary | std::ios::ate);
  std::streamoff size = in.tellg();
  if (size < 4 || size % 4)
    throw std::runtime_error(path);
  Words v(size / 4);
  in.seekg(0);
  if (!in.read(reinterpret_cast<char *>(v.data()), size))
    throw std::runtime_error(path);
  return v;
}

struct Corpus {
  Words t, pos, bounds;
  std::vector<std::uint16_t> book;
  std::vector<bool> letter;

  Corpus(const std::string &index, const std::string &out)
      : t(read(index + "/text")), pos(read(index + "/positions")),
        bounds(read(index + "/counts")), book(t.size()),
        letter(bounds.size() - 1) {
    if (t[0] || t[1] || t.back() || bounds[1] || bounds.back() != pos.size())
      throw std::runtime_error("index boundaries");
    for (Id i : read(out + "/letters"))
      letter.at(i) = true;
    Words starts = read(out + "/starts");
    if (starts.size() > 65536 || starts.front() != 2 ||
        starts.back() != t.size())
      throw std::runtime_error("book boundaries");
    for (Id i = 1; i < starts.size(); ++i) {
      if (starts[i - 1] >= starts[i] || t.at(starts[i] - 1))
        throw std::runtime_error("incomplete book");
      std::fill(book.begin() + starts[i - 1], book.begin() + starts[i], i);
    }
  }
};

// Three distinct witnesses suffice. More witnesses cannot change these tests.
struct Three {
  Id a = 0, b = 0, c = 0;
  void add(Id x) {
    if (!a)
      a = x;
    else if (!b && x != a)
      b = x;
    else if (!c && x != a && x != b)
      c = x;
  }
  int n() const { return c ? 3 : b ? 2 : a ? 1 : 0; }
};

struct Cell {
  Id count = 0, first = 0, blocked = 0;
  Three books, preceding;
};

struct Trace {
  std::array<Cell, R> d{};
  Id middle = 0;
};

struct Pair {
  Trace side[2]{};
  Id mark = 0;
};

struct Choice {
  Id next = 0, support = 0, total = 0;
};

class Collector {
  Corpus c;
  std::ofstream local, pairs, cells;
  Words count, touched;
  std::vector<Three> books;
  std::vector<Pair> targets;
  Words changed;
  Id clock = 0;
  std::uint64_t n_local = 0, n_pairs = 0, n_cells = 0;

  Choice winner(Positions ps, int d, bool single) {
    Choice best;
    for (Id p : ps) {
      if (d == 2 && !c.t[p + 1])
        continue;
      Id z = c.t[p + d];
      if (!count[z])
        touched.push_back(z);
      ++best.total;
      ++count[z];
      if (d == 1 && !single)
        books[z].add(c.book[p]);
    }
    for (Id z : touched) {
      if (count[z] > best.support ||
          (count[z] == best.support && z < best.next)) {
        best.next = z;
        best.support = count[z];
      }
      if (single && d == 1) {
        std::array<Id, 2> key{c.t[ps.front()], z};
        pairs.write(reinterpret_cast<const char *>(key.data()), sizeof(key));
        ++n_pairs;
      }
    }
    if (!single && books[best.next].n() < 2)
      best.support = 0;
    for (Id z : touched) {
      count[z] = 0;
      books[z] = {};
    }
    touched.clear();
    return best;
  }

  void suffix(Positions ps, Id a, Id b, Id x) {
    bool single = !b;
    if (!single && ps.size() < 8)
      return;
    auto last = winner(ps, 1, single);
    if (!last.support)
      return;
    auto two = single ? winner(ps, 2, true) : Choice{};
    std::array<Id, 9> row{
        a,          b,        x,           last.next, last.support,
        last.total, two.next, two.support, two.total};
    local.write(reinterpret_cast<const char *>(row.data()), sizeof(row));
    ++n_local;
  }

  void origins(Positions ps, Id a, Id x) {
    if (!c.letter[x] || ps.size() < 64 || (a && !c.letter[a]))
      return;
    Id possible[2][R]{};
    for (Id p : ps) {
      for (int s = 0; s < 2; ++s) {
        int sign = s == 0 ? 1 : -1;
        Id at = p - ((s == 1 && a) ? 1 : 0);
        int limit = 1;
        while (limit < R && c.t[at + sign * limit])
          ++limit;
        if (!++clock)
          throw std::runtime_error("too many occurrences");
        for (int d = 1; d <= limit; ++d) {
          ++possible[s][d - 1]; // The next token can also be End.
          Id z = c.t[at + sign * d];
          if (!c.letter[z] || z == a || z == x)
            continue;
          Pair &rec = targets[z];
          Trace &line = rec.side[s];
          if (!rec.mark)
            changed.push_back(z);
          Cell &target = line.d[d - 1];
          ++target.count;
          if (d > 1) {
            ++line.middle;
            target.books.add(c.book[p]);
            target.preceding.add(c.t[at + sign * (d - 1)]);
          }
          if (rec.mark == clock)
            continue;
          rec.mark = clock;
          ++target.first;
          for (int k = d; k < limit; ++k)
            ++line.d[k].blocked;
        }
      }
    }
    for (Id z : changed) {
      auto &rec = targets[z];
      auto amount = std::max(rec.side[0].middle, rec.side[1].middle);
      if (amount >= 12 && amount * 10 >= ps.size()) {
        cells << a << '\t' << x << '\t' << z << '\t' << ps.size();
        for (int s = 0; s < 2; ++s)
          for (int k = 0; k < R; ++k) {
            auto &h = rec.side[s].d[k];
            cells << '\t' << h.count << '\t' << h.first << '\t'
                  << possible[s][k] << '\t' << possible[s][k] - h.blocked
                  << '\t' << h.books.n() << '\t' << h.preceding.n();
          }
        cells << '\n';
        ++n_cells;
      }
      rec = {};
    }
    changed.clear();
  }

public:
  Collector(const std::string &index, const std::string &out)
      : c(index, out), local(out + "/suffix", std::ios::binary),
        pairs(out + "/pairs", std::ios::binary), cells(out + "/counts.tsv"),
        count(c.letter.size()), books(count.size()), targets(count.size()) {}

  void run() {
    for (Id x = 1; x < c.letter.size(); ++x) {
      Positions ps(c.pos.data() + c.bounds[x], c.bounds[x + 1] - c.bounds[x]);
      suffix(ps, 0, 0, x);
      origins(ps, 0, x);
      std::size_t j = 0;
      while (j < ps.size()) {
        std::size_t first = j;
        Id b = c.t[ps[first] - 1];
        while (j < ps.size() && c.t[ps[j] - 1] == b)
          ++j;
        if (!b || j - first < 8)
          continue;
        auto sub = ps.subspan(first, j - first);
        suffix(sub, 0, b, x);
        origins(sub, b, x);
        for (std::size_t i = first; i < j;) {
          std::size_t k = i;
          Id a = c.t[ps[k] - 2];
          while (i < j && c.t[ps[i] - 2] == a)
            ++i;
          if (a)
            suffix(ps.subspan(k, i - k), a, b, x);
        }
      }
    }
    for (auto f : {&local, &pairs, &cells}) {
      f->close();
      if (!*f)
        throw std::runtime_error("failed output");
    }
    std::cout << n_local << " suffixes, " << n_pairs << " adjacencies, "
              << n_cells << " candidate intervals\n";
  }
};

int main(int argc, char **argv) {
  if (argc != 3)
    throw std::runtime_error("collect INDEX OUT");
  Collector(argv[1], argv[2]).run();
}
