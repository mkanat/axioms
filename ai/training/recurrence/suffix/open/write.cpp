// Test Start and a single final Collection on every opening. No B or C
// selection and no recurrence frame table. Literal Whole remains the fallback.
#include "../../choose.hpp"
#include <iostream>
#include <unordered_set>

struct Candidate {
  Id votes = 0, origin = 0;
  uint8_t donor = 0, step = 0;
  bool tied = false, forms = false, pages = false;
  void lead(Candidate other) {
    if (other.votes > votes)
      *this = other;
    else if (other.votes && other.votes == votes) {
      if (other.origin < origin)
        *this = other;
      tied = true;
    }
  }
};

struct Scope {
  Id unchanged = 0;
  Choice observed[max_width + 1] = {};
  std::array<Candidate, max_width + 1> moved = {};

  Id own(Id allowed) const {
    Id best = 0;
    for (Id w = 1; w <= max_width; w++) {
      if (!(allowed & (1u << w)))
        continue;
      auto a = observed[w], b = observed[best];
      if (!best || a.count > b.count ||
          (a.count == b.count && a.first < b.first))
        best = w;
    }
    return best;
  }
};
struct Decision {
  Id returns = 0, one_count = 0;
  Scope scope;
  Candidate single;
};

struct Origin {
  Id pos, width, step;
};

struct TextHash {
  size_t operator()(const Text &words) const {
    size_t h = 0;
    for (auto w : words)
      h = h * 1000003 + w;
    return h;
  }
};

struct Writer {
  Corpus train;
  Text positions, page;
  std::unordered_map<Text, Decision, TextHash> memory;
  Writer(const std::string &index, const std::string &folder)
      : train(index, folder), positions(read<Id>(index + "/positions")),
        page(train.text.size()) {
    for (Id r = 0; r < train.rows(); r++)
      std::fill(page.begin() + train.starts[r],
                page.begin() + train.starts[r + 1], r);
  }

  Line candidates(Line ending) const {
    Id x = ending.back();
    auto first = positions.begin() + train.bounds.at(x),
         stop = positions.begin() + train.bounds.at(x + 1);
    for (Id j = 1; j < 3 && j < ending.size(); ++j) {
      auto range =
          std::ranges::equal_range(first, stop, ending[ending.size() - 1 - j],
                                   {}, [&](Id p) { return train.text[p - j]; });
      first = range.begin();
      stop = range.end();
    }
    return Line(first, stop);
  }

  Line match(Line ending, Text &buffer) const {
    if (ending.size() <= 3)
      return candidates(ending);
    Line hits = candidates(ending);
    Id last = ending.size() - 1;
    for (Id j = 2; j + 1 < ending.size() && hits.size() > 32; ++j) {
      Line other = candidates(ending.first(j + 1));
      if (other.size() < hits.size()) {
        last = j;
        hits = other;
      }
    }
    for (Id p : hits) {
      if (p < last || p - last + ending.size() > train.text.size())
        continue;
      if (std::equal(ending.begin(), ending.end(),
                     train.text.begin() + p - last))
        buffer.push_back(p - last + ending.size() - 1);
    }
    return buffer;
  }

  Occurrence at(Origin o) const {
    auto r = page[o.pos];
    return {r, o.pos + 1 - train.starts[r], o.width, o.step};
  }
  Origin earliest(Id p, Id size) const {
    Id r = page[p], q = p + 1 - train.starts[r];
    auto row = train.line(r);
    if (q > size && train.letters(row[0])) {
      for (Id j = q; j < q + horizon && j < row.size(); ++j) {
        if (row[j] != row[0])
          continue;
        Id width = 0;
        bool rare = false;
        for (Id w = 1; w <= max_width && w + size <= q && j + w <= row.size();
             w++) {
          Id x = row[w - 1];
          if (x != row[j + w - 1])
            break;
          if (!train.letters(x))
            continue;
          rare |= train.count(x) < 100000;
          if (rare)
            width = w;
        }
        if (width)
          return {p, width, j - q};
      }
    }
    return {p, 0, horizon};
  }

  bool same(Id p, const Proposal &words) const {
    for (auto w : words) {
      if (train.text[++p] != w)
        return false;
      if (!w)
        break;
    }
    return true;
  }

  Candidate marked(const std::vector<Origin> &positive, Id width) const {
    std::unordered_map<Proposal, Candidate, ProposalHash> votes;
    for (auto o : positive) {
      auto s = at(o);
      auto &v = votes[expand(train, s, width)];
      if (v.votes) {
        if (page[v.origin] != s.row)
          v.pages = true;
        if (v.donor != s.width ||
            !std::ranges::equal(train.line(page[v.origin]).first(v.donor),
                                s.start(train)))
          v.forms = true;
      }
      if (!v.votes || v.origin > o.pos) {
        v.origin = o.pos;
        v.donor = o.width;
        v.step = o.step;
      }
      ++v.votes;
    }
    Candidate leader;
    for (auto &[k, v] : votes)
      leader.lead(v);
    return leader;
  }

  void compare(Line sites, const std::vector<Origin> &positive, Scope &scope,
               Id maximum) const {
    // Each unchanged witness for the original whole winner still votes for
    // one common literal answer. Fewer marked votes can never win a return.
    if (positive.size() < 2 || positive.size() < scope.unchanged)
      return;
    bool possible = false;
    for (Id w = 1; w <= maximum; w++) {
      auto winner = marked(positive, w);
      if (winner.votes >= 2 && winner.votes >= scope.unchanged) {
        scope.moved[w] = winner;
        possible = true;
      }
    }
    if (!possible || positive.size() == sites.size())
      return;
    // Only here can resolving the literal plurality change a decision.
    std::unordered_set<Id> omit;
    for (auto o : positive)
      omit.insert(o.pos);
    std::unordered_map<Proposal, Choice, ProposalHash> raw;
    for (Id p : sites) {
      if (omit.contains(p))
        continue;
      auto &vote = raw[expand(train, at({p, 0, horizon}), 0)];
      if (!vote.count++ || p < vote.first)
        vote.first = p;
    }
    auto other = mode(raw);
    for (auto &m : scope.moved) {
      if (m.votes < other.count ||
          (m.votes == other.count && other.first < m.origin))
        m = {};
      else
        m.tied |= m.votes == other.count;
    }
  }

  Decision decide(Line ending, Id n, const Proposal &base) const {
    Text extra;
    Line sites = match(ending, extra);
    if (sites.size() != n)
      throw std::runtime_error("Wrong suffix support");
    Decision result;
    auto &own = result.scope;
    Scope one;
    std::vector<Origin> all, single;
    for (Id p : sites) {
      auto o = earliest(p, ending.size());
      bool literal = same(p, base);
      if (o.width) {
        all.push_back(o);
        auto &count = own.observed[o.width];
        if (!count.count++ || count.first > p)
          count.first = p;
      } else
        own.unchanged += literal;
      if (o.width && train.count(train.line(page[p])[0]) < 100000)
        single.push_back({p, 1, o.step});
      else
        one.unchanged += literal;
    }
    result.returns = all.size();
    result.one_count = single.size();
    compare(sites, all, own, max_width);
    compare(sites, single, one, 1);
    result.single = one.moved[1];
    return result;
  }

  void emit(std::ostream &out, Line prompt, Id width, Candidate v) const {
    if (!width || !v.votes) {
      out << "\t-";
      return;
    }
    auto s = at({v.origin, v.donor, v.step});
    out << '\t' << width << ' ' << v.votes << ' ' << v.tied << ' ' << v.origin
        << ' ' << Id(v.donor) << ' ' << Id(v.step) << ' ' << v.pages << ' '
        << v.forms;
    for (auto x : expand(train, s, width)) {
      out << ' ' << (x >= slot ? prompt[x - slot] : x);
      if (!x)
        break;
    }
  }

  void run(const std::string &base) {
    std::ifstream file(base + ".requests");
    std::ofstream out(base + ".tsv");
    if (!file || !out)
      throw std::runtime_error("Missing input");
    out << "row\tcut\twidth\treturns\tsingle\tone\town\n";
    Id r, q, length, n, allowed;
    while (file >> r >> q >> length >> n >> allowed) {
      if (!length || length >= q || !allowed || n < 3)
        throw std::runtime_error("Invalid request");
      Text first(std::min(q - length, max_width)), ending(length);
      for (auto &x : first)
        file >> x;
      for (auto &x : ending)
        file >> x;
      Proposal literal;
      for (auto &x : literal)
        file >> x;
      if (!file)
        throw std::runtime_error("Incomplete request");
      auto [it, new_group] = memory.try_emplace(ending);
      if (new_group)
        it->second = decide(ending, n, literal);
      auto &g = it->second;
      Id w = g.scope.own(allowed);
      if (!w || w > first.size())
        throw std::runtime_error("Wrong receiver width");
      out << r << '\t' << q << '\t' << w << '\t' << g.returns << '\t'
          << g.one_count;
      emit(out, first, allowed & 2 ? 1 : 0, g.single);
      emit(out, first, w, g.scope.moved[w]);
      out << '\n';
    }
    out.close();
    if (!out || !file.eof())
      throw std::runtime_error("Incomplete output");
    std::cout << memory.size() << " distinct eligible suffixes\n";
  }
};

int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error(
        "Expected training index, spelling metadata and request prefix");
  Writer(argv[1], argv[2]).run(argv[3]);
}
