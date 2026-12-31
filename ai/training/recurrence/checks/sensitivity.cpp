// The selected geometry stays fixed. Change only who votes and how an equal
// vote is resolved, applying the same intervention to both writing rules.
#include "ballot.hpp"
#include <map>
#include <sstream>
#include <tuple>

enum Policy { All, First, Last, Reverse };
using Votes = array<Vote, 4>;

struct PageBallot {
  vector<Candidate> all, first, last;
  int previous = -1;
  void record(int page, Candidate proposal) {
    if (page < previous)
      throw runtime_error("Page order violated");
    if (page != previous) {
      first.push_back(proposal);
      last.push_back(proposal);
    } else
      last.back() = proposal;
    previous = page;
    all.push_back(proposal);
  }
  Votes decide() {
    if (all.empty())
      throw runtime_error("No candidates");
    sort(all.begin(), all.end());
    Vote a = elect(all);
    Votes v{a, a, a, a};
    if (a.tied) {
      for (auto &choice : all)
        choice.position = -choice.position;
      v[Reverse] = elect(all);
      v[Reverse].first *= -1;
    }
    if (first.size() != all.size()) {
      sort(first.begin(), first.end());
      sort(last.begin(), last.end());
      v[First] = elect(first);
      v[Last] = elect(last);
    }
    return v;
  }
};

struct Result {
  Votes choices;
  int sites, pages;
  explicit Result(PageBallot &vote)
      : choices(vote.decide()), sites(vote.all.size()),
        pages(vote.first.size()) {}
};
struct Suffix {
  const Ledger &data;
  vector<int> positions, counts;
  map<vector<int>, Result> cache;
  Suffix(const Ledger &index, string root)
      : data(index), positions(load_file<int>(root + "/index/positions")),
        counts(load_file<int>(root + "/index/counts")) {}
  // Locate a short part of the chosen suffix. Every retained occurrence must
  // supply the entire suffix ending at the same place.
  vector<int> occurrences(Row k) const {
    auto range = [&](int i) {
      int k0 = k[i], a = k[i - 1], b = k[i - 2];
      auto order = [&](int pos) {
        int prev = data.words[pos - 1];
        return pair(prev, prev ? data.words[pos - 2] : 0);
      };
      return ranges::equal_range(positions.begin() + counts[k0],
                                 positions.begin() + counts[k0 + 1], pair(a, b),
                                 ranges::less{}, order);
    };
    int best = 2;
    auto small = range(best);
    for (int j = 3; j < (int)k.size(); j++) {
      auto hits = range(j);
      if (hits.size() < small.size()) {
        best = j;
        small = hits;
      }
    }
    vector<int> selected;
    for (int pos : small) {
      int start = pos - best;
      if (start >= 0 && start + k.size() <= data.words.size() &&
          equal(k.begin(), k.end(), data.words.begin() + start))
        selected.push_back(start + k.size() - 1);
    }
    sort(selected.begin(), selected.end());
    return selected;
  }
  Reply following(int pos) const {
    Reply reply = {};
    for (int &x : reply)
      if (!(x = data.words[++pos]))
        break;
    return reply;
  }
  const Result &collect(Row prompt, int width) {
    if (width < 3 || width > (int)prompt.size())
      throw runtime_error("Invalid suffix width");
    vector<int> key(prompt.end() - width, prompt.end());
    auto it = cache.find(key);
    if (it != cache.end())
      return it->second;
    PageBallot box;
    for (int pos : occurrences(key)) {
      int page = upper_bound(data.starts.begin(), data.starts.end(), pos) -
                 data.starts.begin() - 1;
      box.record(page, {following(pos), pos});
    }
    return cache.try_emplace(key, box).first->second;
  }
};
struct Moved {
  const Ledger &data;
  map<tuple<int, vector<int>, vector<int>>, Result> cache;
  explicit Moved(const Ledger &index) : data(index) {}
  const Result &collect(Row prompt, int group, int w, int b, int c) {
    auto pattern =
        tuple(w, vector<int>(prompt.begin() + w, prompt.begin() + w + b),
              vector<int>(prompt.end() - c, prompt.end()));
    auto it = cache.find(pattern);
    if (it != cache.end())
      return it->second;
    auto f = data.frames[group];
    PageBallot box;
    for (int i = f.offset; i < f.offset + f.n; i++) {
      auto s = data.sites[i];
      if (s.q - s.w < b + c)
        continue;
      auto d = data.row(s.r);
      if (ranges::equal(d.subspan(s.w, b), get<1>(pattern)) &&
          ranges::equal(d.subspan(s.q - c, c), get<2>(pattern)))
        box.record(s.r, {complete(data, i, w), i});
    }
    return cache.try_emplace(pattern, box).first->second;
  }
};
vector<string> fields(ifstream &in) {
  string line;
  if (!getline(in, line))
    throw runtime_error("Truncated results");
  istringstream record(line);
  vector<string> items;
  while (getline(record, line, '\t'))
    items.push_back(line);
  return items;
}

int main(int argc, char **argv) {
  if (argc != 6)
    throw runtime_error("Expected lead, study, suffix, split and destination");
  Ledger data(argv[1], argv[2]);
  Suffix suffix(data, argv[1]);
  Moved shifted(data);
  string name = string(argv[2]) + "/" + argv[4],
         control = string(argv[3]) + "/" + argv[4];
  ifstream openings(name + ".requests"), writer(name + ".tsv"),
      solo(control + ".tsv"), trace(control + ".evidence");
  ofstream f(argv[5]);
  fields(writer);
  fields(solo);
  fields(trace);
  if (!openings || !f)
    throw runtime_error("File open failed");
  f << "row\tcut";
  for (string mode : {"ordinary", "first", "last", "reverse"})
    f << '\t' << mode << "_suffix\t" << mode << "_move\t" << mode << "_votes";
  f << '\n';
  int row, q;
  while (openings >> row >> q) {
    vector<int> p(q);
    for (auto &x : p)
      openings >> x;
    string rest;
    getline(openings, rest);
    auto a = fields(writer), b = fields(solo), e = fields(trace);
    for (auto record : {&a, &b, &e})
      if (stoi(record->at(0)) != row || stoi(record->at(1)) != q)
        throw runtime_error("Different prompts");
    int w = stoi(a.at(3));
    auto &movement =
        shifted.collect(p, stoi(a.at(2)), w, stoi(a.at(4)), stoi(a.at(5)));
    auto &end = suffix.collect(p, stoi(b.at(2)));
    if (movement.sites != stoi(a.at(6)) || movement.pages != stoi(a.at(7)) ||
        end.sites != stoi(b.at(3)) || end.pages != stoi(b.at(4)))
      throw runtime_error("Different alignment support");
    f << row << '\t' << q;
    for (auto rule : {All, First, Last, Reverse}) {
      Vote m = movement.choices[rule], l = end.choices[rule];
      int h = data.sites[m.first].h;
      auto raw = render(p, suffix.following(l.first)),
           move = render(p, complete(data, m.first, w));
      if (rule == All) {
        auto proof = to_string(m.count) + " " + to_string(m.tied) + " " +
                     to_string(m.first) + " " + to_string(h);
        if (raw != b.at(5) || move != a.at(15) || proof != a.at(16) ||
            l.count != stoi(e.at(2)) || l.tied != (stoi(e.at(3)) > 1) ||
            l.first != stoi(e.at(4)))
          throw runtime_error("Different original vote on row " +
                              to_string(row) + " cut " + to_string(q));
      }
      f << '\t' << raw << '\t' << move << '\t' << l.count << ' ' << l.tied
        << ' ' << l.first << ' ' << m.count << ' ' << m.tied << ' ' << m.first
        << ' ' << h;
    }
    f << '\n';
  }
  string rest;
  f.close();
  if (!openings.eof() || !f || getline(writer, rest) || getline(solo, rest) ||
      getline(trace, rest))
    throw runtime_error("Record count or output mismatch");
  cout << argv[4] << " verified " << shifted.cache.size() << " moved, "
       << suffix.cache.size() << " suffix tallies\n";
}
