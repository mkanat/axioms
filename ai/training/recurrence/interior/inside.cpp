// After an alignment has selected its witnesses, can their interiors
// distinguish among the continuations those witnesses offered?
#include "compare.hpp"
#include <iostream>
#include <map>
#include <sstream>

namespace interior {
struct Question {
  Id number, row, cut, frame, width, b, c, literal, pool, matched, sites, first;
  Text visible;

  bool read(std::istream &f) {
    if (!(f >> number))
      return false;
    if (!(f >> row >> cut >> frame >> width >> b >> c >> literal >> pool >>
          matched >> sites >> first) ||
        !width || width > max_width || b < 2 || c < 3 || cut < width + b + c ||
        literal > cut || !pool)
      throw std::runtime_error("Invalid alignment request");
    visible.resize(cut);
    for (auto &x : visible)
      if (!(f >> x) || !x || x >= slot)
        throw std::runtime_error("Invalid prompt");
    return true;
  }
  bool post() const { return matched == 0; }
  Line prefix() const { return Line(visible).subspan(width); }
};

struct Study {
  Corpus corpus;
  Matrix matrix;
  Study(const std::string &index, const std::string &work)
      : corpus(index, work), matrix(work) {}

  std::vector<Site> compare(const Question &q, Line donors, Edges trim) const {
    Line p = q.prefix();
    Origins all(trim.inside(p)), deep(trim.inside(p, 1));
    std::vector<Site> entries;
    entries.reserve(donors.size());
    for (Id i : donors) {
      Occurrence s = matrix.sites[i];
      Line d = s.before(corpus);
      Id length = std::max(d.size(), p.size()) - std::min(d.size(), p.size());
      // The later task starts *after* an observed full return of Y.
      if (q.post())
        s.cut += s.width;
      auto words = expand(corpus, s, q.post() ? 0 : q.width);
      entries.push_back({i, length, 0, words, all.compare(trim.inside(d)),
                         deep.compare(trim.inside(d, 1))});
    }
    return entries;
  }

  std::string evaluate(const Question &q, Line pool, std::string &sites) const {
    if (pool.size() != q.pool)
      throw std::runtime_error("Different anchor support");
    Edges anchor{q.b, q.c};
    Line p = q.prefix();
    std::pair<bool, Id> best{};
    Text donors;
    Edges trim{q.b, std::max(q.c, q.literal)};
    for (Id i : pool) {
      auto d = matrix.sites[i].before(corpus);
      Edges fill = anchor.extend(p, d);
      Id total = std::min<Id>(std::min(p.size(), d.size()), fill.b + fill.c);
      auto key = std::pair(p.size() == d.size() && total == p.size(), total);
      if (key < best)
        continue;
      if (key > best) {
        donors.clear();
        best = key;
        trim = {q.b, std::max(q.c, q.literal)};
      }
      donors.push_back(i);
      // Any position reached from either edge in any tied donor is
      // excluded from every donor's comparison in this request.
      trim.b = std::max(trim.b, fill.b);
      trim.c = std::max(trim.c, fill.c);
    }
    if (!q.post() && (donors.size() != q.sites || best.second != q.matched))
      throw std::runtime_error("Different extended edge support");

    std::ostringstream out;
    out << q.number << '\t' << q.row << '\t' << q.cut << '\t' << best.second
        << '\t' << trim.b << '\t' << trim.c << '\t' << trim.inside(p).size();
    Votes votes;
    auto candidates = compare(q, donors, trim);
    auto edge = choose(candidates, 0, votes);
    if (!q.post() && edge.voter.first != q.first)
      throw std::runtime_error("Different edge vote");
    for (auto &x : candidates)
      x.support = votes.at(x.proposal).count;
    report(out, edge);
    auto tie = edge;
    bool empty = trim.inside(p).empty();
    for (Id j = 1; j < std::size(methods); ++j) {
      auto r = empty ? edge : choose(candidates, j, votes);
      if (j == 10)
        tie = r;
      report(out, r);
    }
    controls_for(out, candidates, edge, tie, votes, empty);
    // Save all allowed choices, without outcomes, for a separate check
    // of what any resolution of a co-leading tie could have recovered.
    if (!q.post() && !empty && edge.voter.tied) {
      std::ostringstream row;
      row << q.number;
      for (auto &x : candidates)
        row << ' ' << x.number;
      sites = row.str();
    }
    if (q.post()) {
      auto raw = compare(q, pool, anchor);
      auto old = choose(raw, 0, votes);
      if (old.voter.first != q.first)
        throw std::runtime_error("Different renewed vote");
      report(out, old);
      for (auto &x : raw)
        x.support = votes.at(x.proposal).count;
      for (Id rule : {2u, 8u, 9u, 10u})
        report(out, choose(raw, rule, votes));
    }
    return out.str();
  }

  void run(const std::string &path) const {
    std::ifstream input(path);
    std::ofstream out(path + ".votes");
    if (!input || !out)
      throw std::runtime_error(path);
    Question q;
    std::vector<Question> requests;
    std::map<Alignment, Text> groups;
    while (q.read(input)) {
      if (!requests.empty() && (requests.front().post() != q.post() ||
                                q.number <= requests.back().number))
        throw std::runtime_error("Inconsistent request order");
      auto a = Alignment({q.frame, q.width, q.b, q.c, 0}, q.visible);
      groups[a].push_back(requests.size());
      requests.push_back(q);
    }
    if (!input.eof() || requests.empty())
      throw std::runtime_error("Invalid stream");
    bool post = requests.front().post();
    out << "index\trow\tcut\tedges\ta\tz\tsize";
    for (auto label : methods)
      out << '\t' << label;
    for (auto label : controls)
      out << '\t' << label;
    if (post)
      out << "\tagain\traw_mass\traw_both\traw_reverse\traw_tie";
    out << '\n';
    std::vector<std::string> results(requests.size()), sites(requests.size());
    Id n = 0;
    for (auto &[a, keys] : groups) {
      Text pool;
      auto all = matrix.members(a.frame);
      Id offset = matrix.groups[a.frame].offset;
      for (Id i = 0; i < all.size(); ++i) {
        auto s = all[i];
        if ((!post || !s.step) && a.admits(s.before(corpus)))
          pool.push_back(offset + i);
      }
      for (Id i : keys)
        results[i] = evaluate(requests[i], pool, sites[i]);
      if (++n % 10000 == 0)
        std::cerr << n << " / " << groups.size() << " alignments\n";
    }
    for (auto &line : results)
      out << line << '\n';
    if (!post) {
      std::ofstream tied(path + ".tied");
      for (auto &line : sites)
        if (!line.empty())
          tied << line << '\n';
      tied.close();
      if (!tied)
        throw std::runtime_error("Incomplete tie inventory");
    }
    out.close();
    if (!out)
      throw std::runtime_error("Incomplete output");
    std::cerr << path << ' ' << requests.size() << " openings\n";
  }
};
} // namespace interior

int main(int argc, char **argv) try {
  if (argc < 4)
    throw std::runtime_error("Expected corpus, work, requests");
  interior::Study study(argv[1], argv[2]);
  for (int i = 3; i < argc; ++i)
    study.run(argv[i]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
