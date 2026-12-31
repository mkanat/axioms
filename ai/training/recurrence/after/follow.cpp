// After a return of the opening X, which words can follow it?
// This program receives no Mass beyond that return.
#include "../choose.hpp"
#include <iostream>
#include <map>

struct Query {
  Id row, q, width, h, old, b, c, fresh, first, votes;
  Text visible;
  bool read(std::istream &in) {
    if (!(in >> row))
      return false;
    in >> q >> width >> h >> old >> b >> c >> fresh >> first >> votes;
    if (!in || width > max_width || width < 1 || h >= horizon ||
        q < width + b + c)
      throw std::runtime_error("Invalid alignment request");
    visible.resize(q + h + width);
    for (auto &w : visible)
      in >> w;
    if (!in || !std::equal(visible.begin(), visible.begin() + width,
                           visible.begin() + q + h))
      throw std::runtime_error("X has not been supplied");
    return true;
  }
};

struct Offer {
  Id index;
  Proposal after;
};
struct Pool {
  std::vector<Offer> offers;
  void enter(const Corpus &c, Id idx, Occurrence s, Id delay) {
    s.cut += delay;
    if (s.cut > c.line(s.row).size())
      return;
    offers.push_back({idx, expand(c, s, 0)});
  }
  void show(std::ostream &out, const Text &ids, Choice pick) const {
    out << '\t' << pick.count << ' ' << pick.tied;
    if (!pick.count) {
      out << " -1\t";
      return;
    }
    auto &selected = offers[ids[pick.first]];
    out << ' ' << selected.index << '\t';
    for (Id j = 0; j < horizon; j++) {
      if (j)
        out << ' ';
      out << selected.after[j];
      if (!selected.after[j])
        break;
    }
  }

  void report(std::ostream &out) const {
    std::unordered_map<Proposal, Choice, ProposalHash> all;
    Text ids;
    for (Id i = 0; i < offers.size(); i++) {
      ids.push_back(i);
      auto &v = all[offers[i].after];
      if (!v.count++)
        v.first = i;
    }
    out << '\t' << ids.size();
    auto m = mode(all);
    show(out, ids, m);
    // Filter only on decisions already made in this new alignment.
    bool tied = false;
    for (Id j = 0; j < horizon && ids.size() > 1; j++) {
      std::unordered_map<Id, Choice> col;
      for (Id id : ids) {
        auto &v = col[offers[id].after[j]];
        if (!v.count++)
          v.first = id;
      }
      auto w = mode(col);
      tied |= w.tied;
      Id winner = offers[w.first].after[j];
      std::erase_if(ids, [&](Id x) { return offers[x].after[j] != winner; });
    }
    show(out, ids, {Id(ids.size()), 0, tied});
  }
};

struct Suite {
  Corpus corpus;
  Matrix m;
  Suite(const std::string &index, const std::string &out)
      : corpus(index, out), m(out) {
    // The new origin is exactly the beginning of a return. Keep all negative
    // opportunities in m.sites for the matched length-only control.
    for (auto &g : m.groups) {
      std::erase_if(g.positive, [](Occurrence s) { return s.step != 0; });
      Support z;
      for (auto s : g.positive) {
        z.add(corpus, s);
        if (z.pages >= 3 && z.types == 3)
          break;
      }
      if (z.pages < 3 || z.types < 3)
        g.positive.clear();
    }
  }

  void old(const Query &q, std::ostream &out) const {
    Line p = q.visible;
    Alignment a({q.old, q.width, q.b, q.c, 0}, p.first(q.q));
    Pool all, returns, voters, first;
    Proposal prior{};
    if (q.votes)
      prior = expand(corpus, m.sites.at(q.first), q.width);
    Id i = m.groups.at(q.old).offset;
    for (auto s : m.members(q.old)) {
      Id idx = i++;
      if (!a.admits(s.before(corpus)))
        continue;
      auto donor = corpus.line(s.row);
      if (s.cut + q.h + s.width > donor.size())
        continue;
      if (!std::equal(p.begin() + q.q, p.begin() + q.q + q.h,
                      donor.begin() + s.cut))
        continue;
      all.enter(corpus, idx, s, q.h + s.width);
      if (s.step != q.h)
        continue;
      returns.enter(corpus, idx, s, q.h + s.width);
      if (q.votes && expand(corpus, s, q.width) == prior)
        voters.enter(corpus, idx, s, q.h + s.width);
    }
    if (voters.offers.size() != q.votes ||
        (q.votes && voters.offers.front().index != q.first))
      throw std::runtime_error("Original votes disagree");
    if (q.votes)
      first.offers.push_back(voters.offers.front());
    first.report(out);
    voters.report(out);
    all.report(out);
    returns.report(out);
  }

  void renew(const Query &q, std::ostream &out) const {
    Pool all, returns;
    Match a;
    if (q.fresh != UINT32_MAX && !m.groups.at(q.fresh).positive.empty()) {
      Line p = Line(q.visible).first(q.q + q.h);
      a = extend(corpus, m, p, q.width, q.fresh);
      Alignment rule(a, p);
      Id i = m.groups[a.frame].offset;
      for (auto s : m.members(a.frame)) {
        Id idx = i++;
        if (!rule.admits(s.before(corpus)))
          continue;
        all.enter(corpus, idx, s, s.width);
        if (!s.step)
          returns.enter(corpus, idx, s, s.width);
      }
      if (returns.offers.size() != a.repeats)
        throw std::runtime_error("Missing return");
    }
    out << '\t' << a.b << '\t' << a.c;
    all.report(out);
    returns.report(out);
  }

  void run(const std::string &path) const {
    std::ifstream in(path);
    std::ofstream out(path + ".next");
    if (!in || !out)
      throw std::runtime_error(path);
    out << "row\tcut";
    for (std::string k : {"first", "voters", "span", "same", "mask", "renew"}) {
      if (k == "mask")
        out << "\tb\tc";
      out << '\t' << k << "_n\t" << k << "_vote\t" << k << "\t" << k
          << "_col_vote\t" << k << "_col";
    }
    out << '\n';
    Query q;
    while (q.read(in)) {
      out << q.row << '\t' << q.q;
      old(q, out);
      renew(q, out);
      out << '\n';
    }
    out.close();
    if (!out || !in.eof())
      throw std::runtime_error("Incomplete run");
  }
};
int main(int argc, char **argv) {
  if (argc != 5)
    throw std::runtime_error("Expected index, tables and both input files");
  Suite s(argv[1], argv[2]);
  s.run(argv[3]);
  s.run(argv[4]);
}
