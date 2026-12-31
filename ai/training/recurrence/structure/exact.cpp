// Recover the Exact first decisions from visible positions. Count literal and
// moving proposals, whole and one position at a time, on exactly the same
// sites.
#include "../choose.hpp"
#include <iostream>
#include <map>
#include <optional>
#include <sstream>

struct Result {
  bool exact;
  Id matched, first;
  Tally votes;
};

struct Request {
  Id row;
  Match a;
  Text visible;
  Id sites, pages, repeats;
  Result answer{};
};

using Groups = std::map<Alignment, Text>;
std::vector<Request> read_requests(const std::string &name, Groups &g) {
  std::ifstream visible(name + ".requests"), issued(name + ".tsv");
  std::string line;
  std::getline(issued, line);
  std::vector<Request> result;
  Id row, cut;
  while (visible >> row >> cut) {
    std::getline(issued, line);
    std::istringstream info(line);
    Request r;
    Id q;
    auto &a = r.a;
    // Read the already selected origin, plus the size of its training pool.
    info >> r.row >> q >> a.frame >> a.width >> a.b >> a.c >> r.sites >>
        r.pages >> r.repeats;
    if (!info || r.row != row || q != cut || !a.width ||
        a.width + a.b + a.c > q)
      throw std::runtime_error("Inconsistent visible positions");
    r.visible.resize(cut);
    for (auto &w : r.visible)
      visible >> w;
    if (!visible)
      throw std::runtime_error("Incomplete opening");
    std::getline(visible, line);
    g[Alignment(a, r.visible)].push_back(result.size());
    result.push_back(std::move(r));
  }
  if (!visible.eof() || std::getline(issued, line) || result.empty())
    throw std::runtime_error("Incomplete ledgers");
  return result;
}

// Preserve the anchors themselves, then extend each towards the other while
// the two aligned Collections remain disjoint.
std::pair<bool, Id> match(Line p, Line d, Id b, Id c) {
  Id n = std::min(p.size(), d.size());
  while (b + c < n && p[b] == d[b])
    ++b;
  while (b + c < n && p[p.size() - 1 - c] == d[d.size() - 1 - c])
    ++c;
  return {p.size() == d.size() && b + c == n, b + c};
}

struct Study {
  Corpus corpus;
  Matrix matrix;
  Study(const std::string &index, const std::string &work)
      : corpus(index, work), matrix(work) {}

  Tally count(Line group, Id width) const {
    Tally t;
    Id last = 0;
    for (Id i : group) {
      auto s = matrix.sites[i];
      if (!t.n || last != s.row)
        ++t.pages;
      ++t.n;
      t.repeats += s.step < horizon;
      last = s.row;
    }
    if (width) {
      t.literal = choose(corpus, matrix, group, 0);
      t.moved = choose(corpus, matrix, group, width);
    }
    return t;
  }

  void evaluate(const Alignment &a, Line trials,
                std::vector<Request> &requests) const {
    auto entries = matrix.members(a.frame);
    Id offset = matrix.groups.at(a.frame).offset;
    Text pool;
    for (Id i = 0; i < entries.size(); ++i)
      if (a.admits(entries[i].before(corpus)))
        pool.push_back(offset + i);
    if (pool.empty())
      throw std::runtime_error("No training sites");
    auto t = count(pool, 0);
    // Different X spellings of the same width use identical positions for P.
    std::map<Text, Text> same;
    for (Id i : trials) {
      auto &r = requests[i];
      if (t.n != r.sites || t.pages != r.pages || t.repeats != r.repeats)
        throw std::runtime_error("Changed training pool");
      same[Text(r.visible.begin() + a.width, r.visible.end())].push_back(i);
    }
    std::optional<Tally> all;
    for (auto &[p, indices] : same) {
      std::pair<bool, Id> best{};
      Text kept;
      for (Id i : pool) {
        auto s = matrix.sites[i];
        auto value = match(p, s.before(corpus), a.left.size(), a.right.size());
        if (value > best) {
          best = value;
          kept.clear();
        }
        if (value == best)
          kept.push_back(i);
      }
      // When no interval extends, the original vote can be reused.
      bool full = kept.size() == pool.size();
      auto votes = full && all ? *all : count(kept, a.width);
      if (full)
        all = votes;
      Result result{best.first, best.second, kept.at(0), votes};
      for (Id i : indices)
        requests[i].answer = result;
    }
  }

  void write(const std::string &output,
             const std::vector<Request> &requests) const {
    std::ofstream file(output);
    file << "row\tcut\tframe\tw\tb\tc\tsites\tpages\trepeats";
    for (auto method : {"literal", "column", "move", "step"})
      file << '\t' << method << '\t' << method << "_vote";
    file << "\tafter\tafter_step\texact\tmatched\tfirst\tpool_sites\tpool_"
            "pages\tpool_repeats\n";
    for (auto &r : requests) {
      auto emit = [&](Choice choice, Id width, bool show = true) {
        auto s = matrix.sites.at(choice.first);
        auto words = expand(corpus, s, width);
        for (Id i = 0; i < horizon; ++i) {
          Id w = words[i];
          file << (i ? ' ' : '\t') << (w >= slot ? r.visible.at(w - slot) : w);
          if (!w)
            break;
        }
        if (show)
          file << '\t' << choice.count << ' ' << choice.tied << ' '
               << choice.first << ' ' << s.step;
      };
      auto &a = r.a;
      auto &t = r.answer.votes;
      file << r.row << '\t' << r.visible.size() << '\t' << a.frame << '\t'
           << a.width << '\t' << a.b << '\t' << a.c << '\t' << t.n << '\t'
           << t.pages << '\t' << t.repeats;
      emit(t.literal.whole, 0);
      emit(t.literal.column, 0);
      emit(t.moved.whole, a.width);
      emit(t.moved.column, a.width);
      emit(t.literal.whole, a.width, false);
      emit(t.literal.column, a.width, false);
      file << '\t' << r.answer.exact << '\t' << r.answer.matched << '\t'
           << r.answer.first << '\t' << r.sites << '\t' << r.pages << '\t'
           << r.repeats << '\n';
    }
    file.close();
    if (!file)
      throw std::runtime_error("Incomplete output");
  }
};

int main(int argc, char **argv) {
  if (argc != 5)
    throw std::runtime_error("Expected corpus, work folder, split and output");
  Study study(argv[1], argv[2]);
  Groups groups;
  auto requests = read_requests(std::string(argv[2]) + "/" + argv[3], groups);
  Id n = 0;
  for (auto &[alignment, ids] : groups) {
    study.evaluate(alignment, ids, requests);
    if (++n % 10000 == 0)
      std::cerr << n << " / " << groups.size() << " alignments\n";
  }
  study.write(argv[4], requests);
  std::cerr << requests.size() << " openings, " << n << " alignments\n";
}
