// Re-derive every supported extension and every writer decision. Visit lengths
// from the most specific to the least specific. Sort the actual occurrences,
// so a prefix occupies a contiguous range for both whole and column choices.
#include "ballot.hpp"
#include <map>
#include <sstream>
#include <tuple>
#include <utility>

struct Fit {
  int group = -1, w = 0, b = 0, c = 0, n = 0;
  bool marginal = false;
  auto rank() const { return tuple(b + c, c, n, -w); }
};
struct Limits {
  int page;
  Key initial;
  int left, right, total;
};

class Selector {
  const Ledger &data;
  vector<vector<int>> returning;

public:
  explicit Selector(const Ledger &index)
      : data(index), returning(index.frames.size()) {
    for (size_t j = 0; j < index.frames.size(); j++) {
      auto f = index.frames[j];
      for (int i = f.offset; i < f.offset + f.n; i++)
        if (index.sites[i].h < 6)
          returning[j].push_back(i);
    }
  }
  Fit examine(Row prompt, int w, int id) const {
    vector<Limits> eligible;
    int maxsize = 0;
    auto p = prompt.subspan(w);
    for (int i : returning.at(id)) {
      auto s = data.sites[i];
      Row d = data.row(s.r).subspan(s.w, s.q - s.w);
      int total = min(p.size(), d.size());
      int cap = min(12, total);
      int b = mismatch(d.begin(), d.begin() + cap, p.begin()).first - d.begin();
      int c =
          mismatch(d.rbegin(), d.rbegin() + cap, p.rbegin()).first - d.rbegin();
      eligible.push_back({s.r, data.x(s.r, s.w), b, c, total});
      maxsize = max(maxsize, min(total, b + c));
    }
    for (int size = maxsize; size >= 5; size--) {
      for (int c = min(12, size - 2); c >= 3 && size - c <= 12; c--) {
        int b = size - c;
        Support support;
        for (auto &a : eligible)
          if (a.total >= size && a.left >= b && a.right >= c)
            support.add(a.page, a.initial);
        if (support.enough())
          return {id, w, b, c, support.n, support.marginal_only()};
      }
    }
    throw runtime_error("No qualifying alignment");
  }
};

struct Result {
  int n = 0, pages = 0, repeats = 0;
  Vote all, by_column, moved, moved_column;
};
using Pattern = tuple<int, vector<int>, vector<int>>;
class Decisions {
  const Ledger &data;
  map<Pattern, Result> memory;

public:
  explicit Decisions(const Ledger &index) : data(index) {}
  const Result &get(Row p, int group, int w, int b, int c) {
    auto [it, fresh] = memory.try_emplace(
        Pattern{w, {p.begin() + w, p.begin() + w + b}, {p.end() - c, p.end()}});
    Result &result = it->second;
    if (!fresh)
      return result;
    auto &left = std::get<1>(it->first);
    auto &right = std::get<2>(it->first);
    vector<Candidate> candidates;
    auto frame = data.frames[group];
    int page = -1;
    for (int i = frame.offset; i < frame.offset + frame.n; i++) {
      auto s = data.sites[i];
      if (s.q - s.w < b + c)
        continue;
      auto d = data.row(s.r);
      if (!ranges::equal(d.subspan(s.w, b), left) ||
          !ranges::equal(d.subspan(s.q - c, c), right))
        continue;
      result.pages += s.r != page;
      page = s.r;
      result.n++;
      result.repeats += s.h < 6;
      candidates.push_back({complete(data, i, 0), i});
    }
    sort(candidates.begin(), candidates.end());
    result.all = elect(candidates);
    result.by_column = elect(candidates, 0);
    for (auto &item : candidates)
      item.answer = complete(data, item.position, w);
    sort(candidates.begin(), candidates.end());
    result.moved = elect(candidates);
    result.moved_column = elect(candidates, 0);
    return result;
  }
};

string ledger_row(const Ledger &data, Row p, int row, Fit f,
                  const Result &exact, const Result &base) {
  if (f.n != exact.repeats)
    throw runtime_error("Inconsistent repeat count");
  ostringstream expected;
  expected << row << '\t' << p.size() << '\t' << f.group << '\t' << f.w << '\t'
           << f.b << '\t' << f.c << '\t' << exact.n << '\t' << exact.pages
           << '\t' << exact.repeats << '\t' << base.n << '\t' << base.repeats;
  auto add = [&](Vote winner, int w) {
    int site = winner.first;
    expected << '\t' << render(p, complete(data, site, w)) << '\t'
             << winner.count << ' ' << winner.tied << ' ' << site << ' '
             << data.sites[site].h;
  };
  add(exact.all, 0);
  add(exact.by_column, 0);
  add(exact.moved, f.w);
  add(exact.moved_column, f.w);
  add(base.moved, f.w);
  add(base.moved_column, f.w);
  for (auto winner : {exact.all, exact.by_column})
    expected << '\t' << render(p, complete(data, winner.first, f.w));
  return expected.str();
}

int main(int argc, char **argv) {
  if (argc != 4)
    throw runtime_error("Expected lead directory, study directory and split");
  Ledger data(argv[1], argv[2]);
  Selector selector(data);
  Decisions tally(data);
  string name = string(argv[2]) + "/" + argv[3];
  ifstream openings(name + ".requests"), writer(name + ".tsv");
  string observed;
  if (!openings || !getline(writer, observed))
    throw runtime_error("Missing openings or output");
  int row, cut, choices, w, id;
  int checked = 0, marginal = 0;
  while (openings >> row >> cut) {
    vector<int> p(cut);
    for (int &word : p)
      openings >> word;
    openings >> choices;
    Fit best;
    for (int j = 0; j < choices; j++) {
      if (!(openings >> w >> id))
        throw runtime_error("Broken request");
      Fit here = selector.examine(p, w, id);
      if (here.rank() > best.rank())
        best = here;
    }
    if (best.marginal) {
      ++marginal;
      if (marginal <= 5)
        cout << "Marginal only at row " << row << " cut " << cut << " frame "
             << best.group << '\n';
    }
    auto &exact = tally.get(p, best.group, best.w, best.b, best.c);
    auto &base = tally.get(p, best.group, best.w, 2, 3);
    auto answer = ledger_row(data, p, row, best, exact, base);
    if (!getline(writer, observed) || answer != observed)
      throw runtime_error("Expected " + answer + " received " + observed);
    ++checked;
  }
  if (!openings.eof() || getline(writer, observed))
    throw runtime_error("Different number of records");
  cout << argv[3] << " verified " << checked << " ledger rows, " << marginal
       << " with no mutually distinct triple\n";
}
