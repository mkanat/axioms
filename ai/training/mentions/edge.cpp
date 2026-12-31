// A suffix of length d at i is always read from the original positions.
// We test all splits and recursively test joins independently.
#include "matrix.hpp"

enum Rule {
  Single,
  Capital,
  Longest,
  Letters,
  Pages,
  Varied,
  Pairs,
  Half,
  Quarter,
  Tenth,
  Move,
  Join,
  Begin,
  End,
  Lead,
  Across,
  Mixed,
  Raw,
  Rotate,
  RotatedPrefix,
  Shared,
  Glue,
  Internal,
  Inside,
  Fuse,
  Guide,
  RawCase,
  SharedCase,
  LeadCase,
  Count
};
using Decision = std::array<uint8_t, Count>;

struct Evidence {
  std::vector<Cell> data;
  Table cells;
  std::vector<std::array<Id, 4>> controls;
  std::vector<uint8_t> flags;
  explicit Evidence(const std::string &dir)
      : data(read<Cell>(dir + "/cells")), cells(read<Chain>(dir + "/table")),
        controls(read<std::array<Id, 4>>(dir + "/controls")),
        flags(read<uint8_t>(dir + "/case")) {
    if (cells.size() != flags.size() || data.size() != controls.size())
      throw std::runtime_error("Inconsistent positions");
  }
  const Cell &at(Id i, Id w) const { return data[cells[i][w - 1]]; }
  bool capital(Id i) const { return flags[i] & 1; }
  bool letters(Id i) const { return flags[i] & 2; }
};

void place(std::vector<Decision> &out, Rule rule, Id a, Id b);
// Bridge a gap between capital runs. Compare the short-word convention
// to any repeated interior use and then to more interior than edge uses.
void bridge(const Evidence &e, Id a, Id b, std::vector<Decision> &out) {
  if (!e.capital(a) || !e.capital(b))
    return;
  bool short_words = true, internal = true, inside = true;
  for (Id i = a + 1; i < b; i++) {
    if (e.capital(i))
      continue;
    Id start = i;
    while (!e.capital(i)) {
      if (!e.letters(i))
        return;
      short_words &= (e.flags[i] & 4) != 0;
      i++;
    }
    auto &s = e.at(i - 1, i - start);
    Id n = e.controls[e.cells[i - 1][i - start - 1]][0];
    internal &= n >= 2;
    inside &= n > s.begin + s.end - s.lead;
  }
  if (short_words)
    place(out, Glue, a, b);
  if (internal)
    place(out, Internal, a, b);
  if (internal && inside)
    place(out, Inside, a, b);
}
uint8_t longer(uint8_t first, uint8_t other) {
  auto length = [](uint8_t d) { return d / Width + d % Width; };
  return length(first) < length(other) ? other : first;
}

struct Inner {
  bool pair = false;
  bool all_cap = false;
  bool join = false;
};
using Prev = std::array<Inner, Width>;

void place(std::vector<Decision> &out, Rule rule, Id a, Id b) {
  // Spans arrive in increasing order of width and then of endpoint.
  // Keep the earliest left edge of equally long answers.
  for (Id p = a; p <= b; p++) {
    uint8_t old = out[p][rule];
    if (b - a > old / Width + old % Width)
      out[p][rule] = (p - a) * Width + (b - p);
  }
}

void predict(const Evidence &e, std::vector<Decision> &out) {
  std::vector<Prev> done(out.size());
  for (Id i = 0; i < out.size(); i++) {
    if (e.cells[i][0])
      done[i][0] = {true, e.capital(i), true};
  }
  for (Id w = 2; w <= Width; w++) {
    for (Id b = w - 1; b < out.size(); b++) {
      if (!e.cells[b][w - 1])
        continue;
      Id a = b + 1 - w;
      auto &s = e.at(b, w);
      auto &here = done[b][w - 1];
      bool words = e.letters(a) && e.letters(b);
      auto consider = [&](Rule rule, bool allow) {
        if (allow)
          place(out, rule, a, b);
      };
      here.all_cap = done[b - 1][w - 2].all_cap && e.capital(b);
      consider(Capital, here.all_cap);
      consider(Longest, s.count);
      consider(Letters, words && s.count);
      consider(Pages, words && s.pages >= 2);
      bool varied = words && s.pages >= 2 && s.changes == 3;
      consider(Varied, varied);
      consider(Begin, words && s.begin);
      consider(End, words && s.end);
      consider(Lead, words && s.lead);
      auto c = e.controls[e.cells[b][w - 1]];
      consider(Raw, words && c[1]);
      consider(Rotate, words && c[2]);
      consider(RotatedPrefix, words && c[3]);
      consider(Shared, words && s.begin && s.end);
      bridge(e, a, b, out);
      bool across = false;
      // Overlap only on an interior Mass. Both parts must be witnessed
      // with at least two *other* inferred opening occurrences.
      for (Id i = a + 1; i < b && words && !across; i++) {
        const auto &l = e.at(i, i - a + 1);
        const auto &r = e.at(b, b - i + 1);
        across = l.begin >= l.lead + 2 && r.end >= r.lead + 2;
      }
      consider(Across, words && across);
      if (w == 2) {
        here.pair =
            s.pages >= 2 &&
            4 * D(s.count) >= std::min(e.at(a, 1).count, e.at(b, 1).count);
      } else {
        here.pair = done[b - 1][w - 2].pair && done[b][1].pair;
      }
      consider(Pairs, words && here.pair);
      if (s.pages < 2)
        continue;
      Id worst = 0;
      for (Id i = a; i < b; i++) {
        Id l = i + 1 - a, r = b - i;
        Id n = std::min(e.at(i, l).count, e.at(b, r).count);
        worst = std::max(worst, n);
        if (4 * D(s.count) >= n && done[i][l - 1].join && done[b][r - 1].join)
          here.join = true;
      }
      consider(Half, words && 2 * D(s.count) >= worst);
      consider(Quarter, words && 4 * D(s.count) >= worst);
      consider(Tenth, words && 10 * D(s.count) >= worst);
      consider(Move, varied && 4 * D(s.count) >= worst);
      consider(Join, words && here.join);
    }
  }
  for (auto &d : out) {
    d[Fuse] = longer(d[Capital], d[Begin]);
    d[RawCase] = longer(d[Capital], d[Raw]);
    d[SharedCase] = longer(d[Capital], d[Shared]);
    d[LeadCase] = longer(d[Capital], d[Lead]);
    d[Guide] = longer(d[Inside], d[Begin]);
    d[Mixed] = d[Lead] ? d[Lead] : d[Capital] ? d[Capital] : d[Move];
  }
}

int main(int argc, char **argv) {
  if (argc != 2)
    throw std::runtime_error("Expected the sample directory");
  std::string dir = argv[1];
  Evidence evidence(dir);
  std::vector<Decision> out(evidence.cells.size());
  predict(evidence, out);
  static_assert(sizeof(Decision) == Count);
  write(dir + "/answers", out);
}
