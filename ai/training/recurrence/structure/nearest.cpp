// Keep the writer's two origins and compare all eligible observations,
// including positions where the opening Collection never returns.
#include "../choose.hpp"
#include <iostream>
#include <numeric>
#include <sstream>

Id span(Line a, Line b) {
  Id n = std::min(a.size(), b.size());
  Id left = 0, right = 0;
  while (left < n && a[left] == b[left])
    ++left;
  while (left + right < n && a[a.size() - 1 - right] == b[b.size() - 1 - right])
    ++right;
  return std::max(a.size(), b.size()) - left - right;
}

struct Request {
  Id row;
  Match selected;
  Id accepted;
  Text visible;
};

std::vector<Request> requests(const std::string &name) {
  std::ifstream visible(name + ".requests"), proposals(name + ".tsv");
  std::string line;
  std::getline(proposals, line);
  std::vector<Request> result;
  Id row, cut;
  while (visible >> row >> cut) {
    Request p;
    std::getline(proposals, line);
    std::istringstream selection(line);
    // Ignore the continuation and never read the original ending.
    Id n;
    auto &a = p.selected;
    selection >> p.row >> n >> a.frame >> a.width >> a.b >> a.c >> p.accepted;
    if (!selection || p.row != row || n != cut || a.b + a.c + a.width > n)
      throw std::runtime_error("Different cuts");
    p.visible.resize(n);
    for (auto &x : p.visible)
      visible >> x;
    if (!visible)
      throw std::runtime_error("Incomplete prompt");
    std::getline(visible, line);
    result.push_back(std::move(p));
  }
  if (!visible.eof() || std::getline(proposals, line) || result.empty())
    throw std::runtime_error("Different ledgers");
  return result;
}

struct Result {
  Id gap, sites, first;
  Choice raw, moved;
  Id length, ends;
};
struct Keep {
  Id minimum = UINT32_MAX;
  Text sites;
  void offer(Id x, Id site) {
    if (x < minimum) {
      minimum = x;
      sites.clear();
    }
    if (x == minimum)
      sites.push_back(site);
  }
};

Result nearest(const Request &p, const Corpus &corpus, const Matrix &m) {
  auto a = p.selected;
  auto entries = m.members(a.frame);
  Id offset = m.groups.at(a.frame).offset;
  Line prompt = Line(p.visible).subspan(a.width);
  Alignment matches(a, p.visible);
  Keep close, length, ends;
  Id all = 0;
  for (Id i = 0; i < entries.size(); ++i) {
    auto other = entries[i].before(corpus);
    if (!matches.admits(other))
      continue;
    ++all;
    Id longer = std::max(prompt.size(), other.size());
    Id shorter = std::min(prompt.size(), other.size());
    Id gap = span(prompt, other);
    close.offer(gap, offset + i);
    length.offer(longer - shorter, offset + i);
    // Omitted prompt positions. This maximizes the size of the two flanks
    // without regard to the intervening length in the candidate.
    ends.offer(prompt.size() - (longer - gap), offset + i);
  }
  if (all != p.accepted || close.sites.empty())
    throw std::runtime_error("Different supporting group");
  auto moved = choose(corpus, m, close.sites, a.width).whole;
  auto compare = [&](const Keep &group) {
    if (group.sites == close.sites)
      return moved.first;
    return choose(corpus, m, group.sites, a.width).whole.first;
  };
  return {close.minimum,
          Id(close.sites.size()),
          close.sites.front(),
          choose(corpus, m, close.sites, 0).whole,
          moved,
          compare(length),
          compare(ends)};
}

void save(const std::string &path, const Corpus &corpus, const Matrix &m,
          const std::vector<Request> &inputs,
          const std::vector<Result> &results) {
  std::ofstream f(path);
  f << "row\tcut\tgap\tcount\tfirst\tplain\tchosen\tvotes\ttied\tstep\tfirst_"
       "move\traw\tmove\tlength_site\tends_site\tlength\tends\n";
  for (size_t i = 0; i < inputs.size(); ++i) {
    auto &p = inputs[i];
    auto r = results[i];
    auto write = [&](Id id, Id width) {
      auto answer = expand(corpus, m.sites.at(id), width);
      for (Id j = 0; j < horizon; ++j) {
        Id w = answer[j];
        f << (j ? ' ' : '\t') << (w >= slot ? p.visible.at(w - slot) : w);
        if (!w)
          break;
      }
    };
    f << p.row << '\t' << p.visible.size() << '\t' << r.gap << '\t' << r.sites
      << '\t' << r.first << '\t' << r.raw.first << '\t' << r.moved.first << '\t'
      << r.moved.count << '\t' << r.moved.tied << '\t'
      << m.sites.at(r.moved.first).step;
    write(r.first, p.selected.width);
    write(r.raw.first, 0);
    write(r.moved.first, p.selected.width);
    f << '\t' << r.length << '\t' << r.ends;
    write(r.length, p.selected.width);
    write(r.ends, p.selected.width);
    f << '\n';
  }
  f.close();
  if (!f)
    throw std::runtime_error("Incomplete nearest results");
}

int main(int argc, char **argv) {
  if (argc != 5)
    throw std::runtime_error("Expected index, recurrence, split and output");
  Corpus corpus(argv[1], argv[2]);
  Matrix m(argv[2]);
  auto inputs = requests(std::string(argv[2]) + "/" + argv[3]);
  std::vector<Result> results(inputs.size());
  Text order(inputs.size());
  std::iota(order.begin(), order.end(), 0);
  // Evaluate a frame's queries together for locality, then recover input order.
  std::sort(order.begin(), order.end(), [&inputs](Id a, Id b) {
    return inputs[a].selected.frame < inputs[b].selected.frame;
  });
  size_t done = 0;
  for (Id i : order) {
    results[i] = nearest(inputs[i], corpus, m);
    if (++done % 25000 == 0)
      std::cerr << done << " prefixes\n";
  }
  save(argv[4], corpus, m, inputs, results);
  std::cerr << results.size() << " closest-site comparisons\n";
}
