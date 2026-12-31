// Compute possibility bounds after writing. No proposals are made here.
#include "bounds.hpp"
#include <iostream>

namespace {
using namespace paths;
using Total = uint64_t;

struct Cost {
  Total possible = 0, events = 0, loss = 0;
  std::array<Total, 5> frequency{};

  void add(Id count, Id amount) {
    if (count == missing)
      return;
    ++possible;
    events += count;
    loss += amount;
    ++frequency[std::min(count, 4u)];
  }

  void write(std::ostream &out) const {
    out << '\t' << possible << '\t' << events << '\t' << loss;
    for (auto x : frequency)
      out << '\t' << x;
  }
};

struct Cases {
  Total n = 0;
  std::array<Total, kinds> partition{};
  Total direct = 0, single = 0, block = 0, added = 0, dropped = 0, extra = 0,
        lost = 0;
  Cost at1, at6;

  void add(Id start, Id now, Id end_one, Id h, const Limit &initial, Id count1,
           Id count6) {
    ++n;
    auto kind = status(start, now, h);
    ++partition[kind];
    bool d = start && end_one >= start + h;
    bool s = initial.step1 >= h;
    bool b = h < horizon ? d : initial.step6 >= h;
    direct += d;
    single += s;
    block += b;
    added += s && !d;
    dropped += d && !s;
    extra += b && !d;
    lost += d && !b;
    if ((count1 == 0) != (kind == attached) ||
        (count6 == 0) != (kind == attached) ||
        (count6 != missing && count1 > count6) ||
        (kind == shorter && (count1 != 1 || count6 != 1)) ||
        (kind == attached && !(d && s && b)))
      throw std::runtime_error("Inconsistent reachability");
    at1.add(count1, start + h - now);
    at6.add(count6, start + h - now);
  }

  void write(std::ostream &out) const {
    out << '\t' << n;
    for (auto x : partition)
      out << '\t' << x;
    out << '\t' << direct << '\t' << single << '\t' << block << '\t' << added
        << '\t' << dropped << '\t' << extra << '\t' << lost;
    at1.write(out);
    at6.write(out);
    out << '\n';
  }
};

struct Summary {
  std::array<std::array<Cases, lengths.size()>, 2> counts{};

  void record(const Row &row, const Row &one, bool clear) {
    for (Id i = 0; i < row.size(); ++i) {
      Releases a(row, i), b(row, i);
      for (Id l = 0; l < lengths.size(); ++l) {
        Id h = lengths[l];
        if (i + h >= row.size())
          break;
        auto e1 = a.events(row, i, h, 1);
        auto e6 = b.events(row, i, h, horizon);
        for (Id c = 0; c <= Id(clear); ++c)
          counts[c][l].add(row[i].width, row[i + h].width, one[i + h].width, h,
                           row[i], e1, e6);
      }
    }
  }

  void write(std::ostream &out, Id k) const {
    for (Id c = 0; c < 2; ++c)
      for (Id l = 0; l < lengths.size(); ++l) {
        out << k << '\t' << c << '\t' << lengths[l];
        counts[c][l].write(out);
      }
  }
};

void run(Source src) {
  Text text(src.target());
  File<Literal> one(src.table("literal", "one"));
  File<Literal> three(src.table("literal", "three"));
  File<Id> rows(src.table("overlap", "rows"));
  File<Id> six(src.table("overlap", "six"));
  require(rows.size() == 2 * text.rows() && one.size() == text.tokens() &&
              three.size() == one.size() && six.size() == one.size(),
          "Bad ledgers");
  Summary low, high;
  Row a, b;
  for (Id j = 0; j < text.rows(); ++j) {
    Id offset = text.starts[j] - j - 2;
    Id size = text.row(j).size();
    auto first = one.view().subspan(offset, size);
    prepare(a, first, first);
    prepare(b, three.view().subspan(offset, size), first);
    for (Id i = 0; i < size; ++i) {
      Id witness = six[offset + i];
      if (i + horizon >= size
              ? witness != missing
              : witness == missing ||
                    bool(witness) != (a[i + horizon].width >= horizon))
        throw std::runtime_error("Different six-position exposure");
    }
    bool clear = !rows[2 * j] && !rows[2 * j + 1];
    low.record(a, a, clear);
    high.record(b, a, clear);
  }
  auto &out = std::cout;
  out << "k\tclear\th\tn\tsilent\tattached\tshorter\talone\tabsent"
         "\tdirect\tsingle\tblock\tsingle_add\tsingle_drop\tblock_add\tblock_"
         "drop";
  for (auto stride : {1, 6})
    for (auto word : {"possible", "events", "loss", "zero", "once", "twice",
                      "thrice", "more"})
      out << '\t' << word << stride;
  out << '\n';
  low.write(out, 1);
  high.write(out, 3);
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 3, "Expected corpus root, split");
  run({argv[1], argv[2]});
} catch (std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
