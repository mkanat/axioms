// Proposals in both directions. No evaluation text to the right of a cut
// and no overlap files enter this pass.
#include "origins.hpp"
#include "pivots.hpp"
#include "unrelated.hpp"
using namespace history;

// Index by the final two Masses since shorter alignments cannot qualify.
struct Pairs {
  std::unordered_map<Wide, std::vector<Site>> occupied;
  static Wide key(View text, Id p) {
    return (Wide(text[p - 1]) << 32) | text[p];
  }
  void clear() { occupied.clear(); }
  void add(View text, Id first, Id stop, Id row) {
    for (Id p = first; p < stop; ++p)
      if (text[p - 1])
        occupied[key(text, p)].push_back({p, row});
  }
  void align(View prefix, View text, Match &m, Id max = missing) const {
    m.reset();
    Id j = prefix.size();
    auto group = occupied.find(key(prefix, j - 1));
    if (group == occupied.end())
      return;
    for (Site s : group->second) {
      if (s.position > max)
        break;
      Id w = 2;
      while (w < j && text[s.position - w] == prefix[j - 1 - w])
        ++w;
      m.add(w, s);
      if (w == j)
        return; // No width strictly inside the proposal is maximal here.
    }
  }
};

struct Foreign : Unrelated {
  using Unrelated::Unrelated;
  Pairs index;
  void align(View prefix, Match &m) const {
    Id need = horizon - prefix.size();
    Id last = next - first > need ? next - need - 1 : first - 2;
    index.align(prefix, text, m, last);
  }
};

struct Writer {
  Pairs prior, same, shuffle;
  Foreign foreign;
  Id beginning = 0;
  std::vector<Reply> past;
  Match e, p, other;
  Vote voter;
  std::array<Pivot, PassCount> pivots{};
  explicit Writer(const Files &f, View train) : foreign(f, train) {}

  void start(Id first, bool initial, Counterpart source) {
    if (initial) {
      prior.occupied.clear();
      shuffle.occupied.clear();
      beginning = first;
      past.clear();
    }
    same.occupied.clear();
    foreign.start(source, foreign.index);
  }
  void finish(View complete, View permuted, Id first, Id row) {
    prior.add(complete, first + 1, complete.size() - 1, row);
    shuffle.add(permuted, first + 1, complete.size() - 1, row);
    past.push_back({}); // End has no opening.
  }

  // Turn a generated Collection into a query against earlier visible text.
  void forward(View visible, View permuted, const Tail &training) {
    if (training[0] == missing)
      return;
    for (Id j = 3; j < horizon && training[j - 1]; ++j) {
      Id need = horizon - j;
      View prefix(training.data(), j);
      prior.align(prefix, visible, e);
      same.align(prefix, visible, p,
                 visible.size() - std::min(visible.size(), size_t(need + 1)));
      auto try_vote = [&](Pass arm, View text, const Match &a,
                          const Match &b = {}) {
        if (pivots[arm].improves(std::max(a.width, b.width), j))
          pivots[arm].keep(voter.tally(text, a, b, need), j);
      };
      try_vote(TE, visible, e);
      try_vote(TP, visible, p);
      try_vote(TJ, visible, e, p);
      shuffle.align(prefix, permuted, other);
      try_vote(TS, permuted, other);
      foreign.align(prefix, other);
      try_vote(TU, foreign.text, other);
    }
  }

  // The ballot is exact for the generated words alone. With width < j,
  // even one more matched position would still be inside that opening.
  void reverse(Pass arm, View visible, Id origin) {
    if (!origin)
      return;
    Tail opening = read(visible, origin);
    for (Id j = 3; j < horizon && opening[j - 1]; ++j) {
      Id i = origin + j - beginning;
      require(i < past.size(), "Cannot consult unobserved training votes");
      const Reply &r = past[i];
      if (pivots[arm].improves(r.width, j))
        pivots[arm].keep(r, j, past[i - 1].column);
    }
  }

  void write(prose::Binary &out, Id number, View visible, View permuted,
             const Local &l, const Reply &t, Id row, Id first) {
    Id pos = visible.size() - 1;
    require(pos == beginning + past.size(), "Misaligned vote stream");
    if (pos > first)
      same.add(visible, pos, pos + 1, row);
    pivots = {};
    forward(visible, permuted, t.answer(foreign.text, true));
    reverse(ET, visible, l.prior.column);
    reverse(PT, visible, l.same.column);
    reverse(JT, visible, l.both.column);
    past.push_back(t);
    for (Id k = 0; k < PassCount; ++k) {
      auto &pivot = pivots[k];
      if (pivot.origin) {
        pivot.number = number;
        pivot.pass = k;
        out.add(pivot);
      }
    }
  }
};

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  File<Id> train(f.index() / "text"), permuted(f.source("permuted"));
  Records<Reply> one(f.table("literal", "one"));
  Records<Local> local(f.source("local"));
  Records<Counterpart> sources(f.source("sources"));
  Input in(f);
  Writer writer(f, train.view());
  prose::Binary out(f.path("pivots"));
  Id n = 0;
  for (Id r = 0; r < in.rows(); ++r) {
    Id begin = in.first(r);
    writer.start(begin, in.initial(r), sources.get());
    for (Id p = begin; p < in.stop(r); ++p, ++n)
      writer.write(out, n, in.text.first(p + 1), permuted.view().first(begin),
                   local.get(), one.get(), r, begin);
    Id stop = in.stop(r) + 1;
    writer.finish(in.text.first(stop), permuted.view().first(stop), begin, r);
    if ((r + 1) % 50000 == 0)
      std::cerr << "Rows " << r + 1 << " cuts " << n << '\n';
  }
  require(n == in.tokens(), "Incorrect number of openings");
  out.close();
  local.close();
  sources.close();
  one.close();
}
