// At the second occurrence of X, can the first rendering of X supply
// another origin? Only a single decision has the option to use it.
#include "recurrence.hpp"
#include <fstream>
#include <set>
#include <sstream>
#include <string>
#include <unordered_map>

struct Terms {
  std::vector<std::string> names{"[Start]", "[End]"};
  std::unordered_map<std::string, int> keys;
  std::set<int> lexical;

  Id id(const std::string &w) {
    if (w == "[Start]" || w == "[End]")
      throw std::runtime_error("Boundary in text");
    auto [p, fresh] = keys.emplace(w, int(names.size()));
    if (fresh)
      names.push_back(w);
    return p->second;
  }
  Text read(const std::string &s, bool end) {
    Text x;
    std::istringstream in(s);
    std::string w;
    while (in >> w)
      x.push_back(id(w));
    if (end)
      x.push_back(END);
    return x;
  }
  Rows row(const std::string &s, bool complete) {
    auto i = s.find('\t');
    if (i == std::string::npos || i != s.rfind('\t'))
      throw std::runtime_error("Expected two fields");
    return {read(s.substr(0, i), true), read(s.substr(i + 1), complete)};
  }
  Corpus train(const std::string &f, const std::string &lex) {
    std::ifstream in(f), word(lex);
    Corpus data;
    std::string line;
    while (std::getline(in, line))
      data.push_back(row(line, true));
    while (word >> line)
      lexical.insert(id(line));
    if (!in.eof() || !word.eof() || data.empty() || lexical.empty())
      throw std::runtime_error("Missing training observations");
    return data;
  }
  void print(Line y) const {
    bool first = true;
    for (Id w : y) {
      if (!first)
        std::cout << ' ';
      std::cout << names.at(w);
      first = false;
    }
  }
};

struct Request {
  int i, j, prior, begin;
  uint64_t order;
  Rows q;
  Request(Terms &w, const std::string &line) {
    auto offset = line.find('\t');
    std::istringstream numbers(line.substr(0, offset));
    if (!(numbers >> i >> j >> prior >> begin >> order))
      throw std::runtime_error("Missing source origins");
    q = w.row(line.substr(offset + 1), false);
    auto &[a, b] = q;
    if (i < 0 || j < i + 3 || j >= int(a.size()) - 1 || a.at(i) != a.at(j))
      throw std::runtime_error("Need a repeated Mass");
    if (b.empty()) {
      if (prior != -1 || begin != 0)
        throw std::runtime_error("Unexpected prior");
    } else if (prior < 0 || prior + 3 > int(b.size()) ||
               (begin != i + 3 && begin != j) || b[prior + 1] != a[i + 1] ||
               b[prior + 2] != a[i + 2] || b[b.size() - 2] != a[begin - 2] ||
               b.back() != a[begin - 1])
      throw std::runtime_error("Unmatched prefix end");
  }
};

struct Sites {
  std::vector<Id> alternatives;
  Id most = START;
  void complete() {
    std::map<Id, int> counts;
    for (Id v : alternatives)
      ++counts[v];
    for (Id v : alternatives)
      if (counts[v] > counts[most])
        most = v;
  }
};

Partition align_twice(const Corpus &data) {
  auto one = learn(data, divide_all(data, {}), {});
  auto two = learn(data, divide_all(data, one), one);
  return divide_all(data, two);
}

struct Prior {
  Id earlier = START, borrow = START, common = START;
  int position = -1;
  const Move *last = nullptr;
};

struct Writer {
  const Terms &terms;
  PositionTable table;
  Recurrence links;
  std::map<Id, Sites> examples;

  Writer(const Terms &w, const Corpus &train)
      : terms(w), table(train, align_twice(train), Origin::Target),
        links(table, w.lexical) {
    for (auto &s : table.sites) {
      if (s.z.width() != 1 || s.z.height() != 1)
        continue;
      auto &r = train[s.row];
      auto x = r.a[s.z.first.x], y = r.b[s.z.first.y];
      if (x != y && terms.lexical.contains(y))
        examples[x].alternatives.push_back(y);
    }
    for (auto &[_, v] : examples)
      v.complete();
  }

  Prior source(const Request &p, const Result &path) const {
    Prior r;
    auto &[a, b] = p.q;
    if (!b.empty()) {
      r.position = p.prior;
      r.earlier = b[r.position];
    }
    for (auto &m : path.taken) {
      auto &v = m.answer;
      if (m.origin.x == p.i && v.proposal.take == 1 &&
          v.proposal.words.size() == 1) {
        auto y = v.proposal.words.front();
        if (a[p.i] != y && terms.lexical.contains(y)) {
          r.earlier = y;
          r.position = m.origin.y;
        }
      }
      if (m.origin.x == p.j)
        r.last = &m;
    }
    auto match = examples.find(a[p.i]);
    if (match != examples.end()) {
      auto &group = match->second;
      r.common = group.most;
      r.borrow = group.alternatives[p.order % group.alternatives.size()];
    }
    return r;
  }

  Vote require(Line a, Line original, At at, Id y) const {
    if (y == START)
      return {};
    Text visible = copy_part(original.first(at.y));
    visible.push_back(y);
    auto vote = table.decide(a, visible, at, Choice::Consistent);
    if (vote.valid() && vote.proposal.words.front() != y)
      throw std::runtime_error("First Mass was not retained");
    return vote;
  }

  Text resume(Line a, Line baseline, At at, const Offer &proposal) const {
    Text b = copy_part(baseline.first(at.y));
    b.insert(b.end(), proposal.words.begin(), proposal.words.end());
    at.x += proposal.take;
    at.y = int(b.size());
    if (at.x < int(a.size())) {
      auto rest = write(a, b, at, table, int(a.size()) * WIDE,
                        Choice::Consistent, Method::Reopen, false);
      b.insert(b.end(), rest.continuation.begin(), rest.continuation.end());
    }
    if (b.back() != END)
      throw std::runtime_error("Unfinished response");
    return b;
  }

  void answer(const Request &p) const {
    auto &[a, b] = p.q;
    At initial{p.begin, int(b.size())};
    auto path = write(a, b, initial, table, int(a.size()) * WIDE,
                      Choice::Consistent, Method::Reopen, true);
    auto r = source(p, path);
    Text full = b;
    full.insert(full.end(), path.continuation.begin(), path.continuation.end());
    const int current = r.last ? r.last->origin.y : -1;
    const bool ask = r.last && r.earlier != START;
    const At at{p.j, current};
    Vote same;
    if (ask && full[current] != r.earlier)
      same = require(a, full, at, r.earlier);
    Vote linked, repeated, exact;
    if (ask) {
      Line visible = Line(full).first(current);
      linked = links.count(a, visible, at, r.earlier);
      repeated = links.count(a, visible, at, START);
      exact = links.count(a, visible, at, r.earlier,
                          {p.j - p.i, current - r.position});
    }
    std::cout << r.position << '\t' << current << '\t' << same.n << '\t'
              << same.sites << '\t' << same.depth << '\t' << same.witness
              << '\t' << terms.names.at(r.borrow) << '\t'
              << terms.names.at(r.common) << '\t' << linked.n << '\t'
              << linked.sites << '\t' << linked.depth << '\t' << linked.witness;
    auto emit = [&](Line line) {
      std::cout << '\t';
      terms.print(line);
    };
    auto carry = [&](const Vote &vote) {
      if (vote.valid())
        emit(resume(a, full, at, vote.proposal));
      else
        emit(full);
    };
    emit(full);
    carry(same);
    if (ask && full[current] != r.earlier) {
      emit(resume(a, full, at, {1, {r.earlier}}));
      Text changed = full;
      if (changed[current] == END)
        changed.push_back(END);
      changed[current] = r.earlier;
      emit(changed);
    } else {
      emit(full);
      emit(full);
    }
    for (Id v : {r.borrow, r.common}) {
      if (ask && full[current] != v)
        carry(require(a, full, at, v));
      else
        emit(full);
    }
    carry(linked);
    carry(repeated);
    carry(linked.valid() && linked.depth >= r.last->answer.depth ? linked
                                                                 : Vote{});
    carry(exact);
    std::cout << '\n';
  }
};

int main(int argc, char **argv) {
  if (argc != 3)
    throw std::runtime_error("Specify training file and lexical spellings");
  Terms terms;
  auto train = terms.train(argv[1], argv[2]);
  Writer group(terms, train);
  std::string s;
  while (std::getline(std::cin, s))
    group.answer(Request(terms, s));
  if (!std::cin.eof() || !std::cout)
    throw std::runtime_error("Incomplete responses");
}
