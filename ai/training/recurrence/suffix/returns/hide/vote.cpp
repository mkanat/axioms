// A paired check. Both searches begin with the same sites for C. The only
// difference between the two ballots is whether the intervening b positions
// immediately after each candidate X have to match the prompt's B.
#include "../../../choose.hpp"
#include <map>
#include <set>

struct Query {
  Id width;
  Text b;
};

struct BallotBox {
  std::unordered_map<Proposal, Choice, ProposalHash> votes;
  void add(Proposal p, Id i) {
    auto &v = votes[p];
    if (!v.count++)
      v.first = i;
  }
};

// Marked and unmarked Collections are disjoint even if spelling out the
// markers would give identical words. We can count the unmarked votes once
// for all recipient widths.
Choice leading(Choice a, Choice b) {
  if (a.count > b.count)
    return a;
  if (a.count < b.count)
    return b;
  return {a.count, std::min(a.first, b.first), true};
}

struct Votes {
  Id count = 0, pages = 0, last = 0;
  BallotBox plain;
  Text positive;
  void add(const Corpus &c, const Occurrence &s, Id i) {
    if (!count || last != s.row)
      ++pages;
    last = s.row;
    ++count;
    if (s.step == horizon)
      plain.add(expand(c, s, 0), i);
    else
      positive.push_back(i);
  }

  struct Answer {
    Id count, pages, positive;
    Choice best;
    Occurrence example;
    Proposal words;
    void emit(std::ostream &out) const {
      out << count << ' ' << pages << ' ' << positive << ' ' << best.count
          << ' ' << best.tied << ' ' << example.row << ' ' << example.cut << ' '
          << example.width << ' ' << example.step;
      for (auto x : words) {
        if (x >= slot)
          out << ' ' << -1 - int(x - slot);
        else
          out << ' ' << x;
        if (!x)
          break;
      }
    }
  };

  std::map<Id, Answer> decide(const Corpus &c,
                              const std::vector<Occurrence> &all,
                              const std::set<Id> &widths) const {
    std::map<Id, Answer> out;
    if (!count)
      throw std::runtime_error("Missing original site");
    auto raw = mode(plain.votes);
    for (auto w : widths) {
      BallotBox moved;
      for (auto i : positive)
        moved.add(expand(c, all[i], w), i);
      Choice choice = leading(raw, mode(moved.votes));
      auto s = all.at(choice.first);
      out.emplace(w, Answer{count, pages, Id(positive.size()), choice, s,
                            expand(c, s, w)});
    }
    return out;
  }
};

struct MassHash {
  size_t operator()(Line a) const {
    size_t h = 0;
    for (auto x : a)
      h = h * 1000003 + x;
    return h;
  }
};
struct Same {
  bool operator()(Line a, Line b) const { return std::ranges::equal(a, b); }
};

struct Writer {
  Corpus c;
  Text page;
  Writer(const std::string &index, const std::string &folder)
      : c(index, folder), page(c.text.size()) {
    for (Id r = 0; r < c.rows(); ++r)
      std::fill(page.begin() + c.starts[r], page.begin() + c.starts[r + 1], r);
  }

  std::vector<Occurrence> sites(Line positions, Id end) const {
    std::vector<Occurrence> out;
    for (auto p : positions) {
      Id r = page.at(p), q = p + 1 - c.starts[r];
      auto row = c.line(r);
      if (!c.letters(row.front()))
        continue;
      bool rare = false;
      for (Id w = 1; w <= max_width && w + 2 + end <= q; ++w) {
        if (!c.letters(row[w - 1]))
          continue;
        rare |= c.count(row[w - 1]) < 100000;
        if (!rare)
          continue;
        Id step = horizon;
        for (Id j = q; j < q + horizon && j + w <= row.size(); ++j)
          if (std::ranges::equal(row.first(w), row.subspan(j, w))) {
            step = j - q;
            break;
          }
        out.push_back({r, q, w, step});
      }
    }
    return out;
  }

  void contrast(const std::vector<Occurrence> &all, Id csize,
                std::span<const Query> queries, std::ostream &out) const {
    Id b = queries.front().b.size();
    Votes hidden;
    std::unordered_map<Line, Votes, MassHash, Same> exact;
    std::set<Id> widths;
    for (const auto &q : queries) {
      exact.try_emplace(q.b);
      widths.insert(q.width);
    }
    for (Id i = 0; i < all.size(); i++) {
      auto site = all[i];
      if (site.width + b + csize > site.cut)
        continue;
      hidden.add(c, site, i);
      auto found = exact.find(site.before(c).first(b));
      if (found != exact.end())
        found->second.add(c, site, i);
    }
    auto proposals = hidden.decide(c, all, widths);
    for (const auto &q : queries) {
      auto observed = exact.at(q.b).decide(c, all, {q.width});
      observed.at(q.width).emit(out);
      out << '\t';
      proposals.at(q.width).emit(out);
      out << '\n';
    }
  }

  void run(const std::string &base) const {
    std::ifstream input(base + ".inputs"),
        raw(base + ".positions", std::ios::binary);
    std::ofstream results(base + ".tsv");
    if (!input || !raw || !results)
      throw std::runtime_error("Cannot open files");
    Id csize, n, amount;
    while (input >> csize >> n >> amount) {
      Text positions(n);
      if (!raw.read(reinterpret_cast<char *>(positions.data()),
                    n * sizeof(Id)) ||
          !std::is_sorted(positions.begin(), positions.end()))
        throw std::runtime_error("Missing sites");
      auto all = sites(positions, csize);
      std::vector<Query> queries(amount);
      for (auto &q : queries) {
        Id b;
        if (!(input >> b >> q.width))
          throw std::runtime_error("Missing query");
        q.b.resize(b);
        for (auto &x : q.b)
          if (!(input >> x))
            throw std::runtime_error("Incomplete query");
      }
      for (Id i = 0; i < amount;) {
        Id j = i + 1;
        while (j < amount && queries[j].b.size() == queries[i].b.size())
          ++j;
        contrast(all, csize, std::span(queries).subspan(i, j - i), results);
        i = j;
      }
    }
    results.close();
    if (!input.eof() || raw.peek() != EOF || !results)
      throw std::runtime_error("Incomplete files");
  }
};

int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error(
        "Expected train index, training metadata and split");
  Writer(argv[1], argv[2]).run(argv[3]);
}
