// Complete L X by observing L Y W and two separate placements L X and X W.
// No L X W anywhere in training may be proposed. The comparisons use the
// same right-hand alternatives for every donor and every direction.
#include "../views.hpp"
#include <bit>
#include <map>
#include <set>

using Link = std::pair<Id, Id>;

struct Positions {
  Text left, right, votes;
  std::vector<Total> occupied;

  void prepare(Examples source, const std::vector<uint8_t> &letters) {
    std::set<Id> starts;
    std::map<Id, Id> ends;
    for (auto &s : source) {
      if (letters[s.near[1]])
        starts.insert(s.near[1]);
      if (letters[s.near[2]])
        ends[s.near[2]]++;
    }
    left.assign(starts.begin(), starts.end());
    occupied.resize(left.size());
    for (auto [w, n] : ends) {
      right.push_back(w);
      votes.push_back(n);
    }
  }
  void mark(Id l, Id r) {
    auto i = std::lower_bound(left.begin(), left.end(), l);
    if (i == left.end() || *i != l)
      return;
    auto j = std::lower_bound(right.begin(), right.end(), r);
    if (j != right.end() && *j == r)
      occupied[i - left.begin()] |= Total(1) << (j - right.begin());
  }

  Id choose(Id i, Line support) const {
    Id word = 0, count = 0;
    for (Id j = 0; j < right.size(); j++) {
      if (occupied[i] & (Total(1) << j))
        continue;
      if (support[j] > count) {
        word = right[j];
        count = support[j];
      } else if (support[j] == count)
        word = 0;
    }
    return word;
  }

  // Each count is one distinct sampled page. Keep unconditional
  // right positions, exact positions about the donor and their reflection.
  void offer(std::ostream &out, Id i, Examples donor) const {
    Id all[64] = {}, signed_pair[64] = {}, mirror[64] = {};
    for (auto &s : donor) {
      Id a = s.near[1], b = s.near[2];
      auto j = std::lower_bound(right.begin(), right.end(), b);
      if (j != right.end() && *j == b) {
        auto k = j - right.begin();
        all[k]++;
        if (a == left[i])
          signed_pair[k]++;
      }
      if (b == left[i]) {
        auto r = std::lower_bound(right.begin(), right.end(), a);
        if (r != right.end() && *r == a)
          mirror[r - right.begin()]++;
      }
    }
    out << ' ' << choose(i, all) << ' ' << choose(i, signed_pair) << ' '
        << choose(i, mirror);
  }
};

struct Task {
  Id x, y, z, v;
};

int main(int argc, char **argv) {
  if (argc != 3)
    throw std::runtime_error("Expected training articles and proposals");
  fs::path root(argv[2]);
  auto rows = boundaries(argv[1]);
  Inventory inv(root);
  Samples samples(root, inv.form.size());
  if (samples.size > 64)
    throw std::runtime_error("Too many sampled pages");
  auto letters = load<uint8_t>(root / "flags");
  std::vector<Positions> table(inv.form.size());
  std::vector<Task> tasks;
  std::ifstream assignments(root / "assignment");
  std::ifstream offers(root / "placement");
  std::map<Link, bool> eligible;
  Id x, y, r, z, level;
  int v;
  bool allowed;
  std::string rest;
  while (offers >> x >> y >> allowed) {
    eligible[{x, y}] = allowed;
    std::getline(offers, rest);
  }
  while (assignments >> x >> y >> r >> z >> v >> level) {
    if (!eligible.at({x, y}) || !eligible.at({r, z}))
      throw std::runtime_error("Invalid matched group");
    if (!eligible.at({x, z}) || !eligible.at({r, y}))
      continue;
    tasks.push_back({x, y, z, Id(v)});
    table[x].prepare(samples[x], letters);
  }
  if (!offers.eof() || !assignments.eof() || tasks.empty())
    throw std::runtime_error("Incomplete assignments");

  scan(root, rows, [&](Id, Id, Id, Line words) {
    inv.all(words, [&](Id at, Id u) {
      if (!at || table[u].left.empty())
        return;
      Id end = at + width(inv.form[u]);
      if (end < words.size())
        table[u].mark(words[at - 1], words[end]);
    });
  });
  auto out = create(root / "completions");
  Total n = 0;
  for (auto [u, donor, swap, loose] : tasks) {
    auto &p = table[u];
    for (Id i = 0; i < p.left.size(); i++) {
      Id available = p.right.size() - std::popcount(p.occupied[i]);
      out << u << ' ' << p.left[i] << ' ' << available << ' '
          << p.choose(i, p.votes);
      p.offer(out, i, samples[donor]);
      p.offer(out, i, samples[swap]);
      p.offer(out, i, loose == UINT32_MAX ? Examples() : samples[loose]);
      out << '\n';
      n++;
    }
  }
  out.close();
  std::cout << tasks.size() << " recipients " << n
            << " distinct training prefixes\n";
}
