// Input for a request ends at the last visible position.
// Record the winning supporting training site for every output.
#include "choose.hpp"
#include <iostream>
#include <map>

struct Writer {
  Corpus corpus;
  Matrix matrix;
  std::map<Alignment, Tally> memory;
  std::ofstream f;
  Writer(const std::string &index, const std::string &out,
         const std::string &name)
      : corpus(index, out), matrix(out), f(name + ".tsv") {
    f << "row\tcut\tframe\tw\tb\tc\tsites\tpages\trepeats\tbase_sites\tbase_"
         "repeats";
    for (auto method :
         {"literal", "column", "move", "step", "base", "base_step"}) {
      f << '\t' << method << "\t" << method << "_vote";
    }
    f << "\tafter\tafter_step\n";
  }
  Tally get(Match a, Line prefix) {
    Alignment k(a, prefix);
    auto [i, fresh] = memory.try_emplace(k);
    if (fresh)
      i->second = decide(corpus, matrix, k);
    return i->second;
  }
  void emit(Line prefix, Choice y, Id width, bool show_vote = true) {
    auto s = matrix.sites[y.first];
    auto proposal = expand(corpus, s, width);
    f << '\t';
    for (Id i = 0; i < horizon; i++) {
      if (i)
        f << ' ';
      Id v = proposal[i];
      f << (v >= slot ? prefix[v - slot] : v);
      if (!v)
        break;
    }
    if (show_vote)
      f << '\t' << y.count << ' ' << y.tied << ' ' << y.first << ' ' << s.step;
  }
  void write(Id row, Line prefix, Match a) {
    auto t = get(a, prefix);
    if (t.repeats != a.repeats)
      throw std::runtime_error("Repeat mismatch");
    auto base = get({a.frame, a.width, 2, 3, 0}, prefix);
    f << row << '\t' << prefix.size() << '\t' << a.frame << '\t' << a.width
      << '\t' << a.b << '\t' << a.c << '\t' << t.n << '\t' << t.pages << '\t'
      << t.repeats << '\t' << base.n << '\t' << base.repeats;
    emit(prefix, t.literal.whole, 0);
    emit(prefix, t.literal.column, 0);
    emit(prefix, t.moved.whole, a.width);
    emit(prefix, t.moved.column, a.width);
    emit(prefix, base.moved.whole, a.width);
    emit(prefix, base.moved.column, a.width);
    emit(prefix, t.literal.whole, a.width, false);
    emit(prefix, t.literal.column, a.width, false);
    f << '\n';
  }
  void run(const std::string &name) {
    std::ifstream input(name + ".requests");
    if (!input)
      throw std::runtime_error("Missing requests");
    Id row, q, n, w, g, processed = 0;
    while (input >> row >> q) {
      Text p(q);
      for (auto &t : p)
        input >> t;
      Match best;
      input >> n;
      for (Id i = 0; i < n; i++) {
        input >> w >> g;
        if (!input || !w || w > max_width || w + 5 > q)
          throw std::runtime_error("Invalid prefix");
        auto a = extend(corpus, matrix, p, w, g);
        if (a.strength() > best.strength())
          best = a;
      }
      if (!best.width)
        throw std::runtime_error("No eligible alignment");
      write(row, p, best);
      if (++processed % 20000 == 0)
        std::cerr << processed << ' ' << memory.size() << '\n';
    }
    f.close();
    if (!input.eof() || !f)
      throw std::runtime_error("Incomplete input or output");
    std::cerr << processed << " openings and " << memory.size()
              << " distinct tallies\n";
  }
};
int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error(
        "Expected index directory, work directory and split");
  std::string name = std::string(argv[2]) + "/" + argv[3];
  Writer(argv[1], argv[2], name).run(name);
}
