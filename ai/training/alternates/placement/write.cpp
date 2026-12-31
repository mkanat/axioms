// Acquire a new follower from an aligned partner. Also try transferring a
// second symbol when there is already a common first symbol. All checks use
// the training paragraphs. The requests contain only pairs of spelling IDs.
#include "../columns.hpp"

using Continuation = std::pair<Id, Id>;
struct Options {
  std::vector<Continuation> words;
  std::vector<bool> seen;
  size_t position(Continuation w) const {
    return std::lower_bound(words.begin(), words.end(), w) - words.begin();
  }
  void record(Continuation w) {
    size_t k = position(w);
    if (k < words.size() && words[k] == w)
      seen[k] = true;
  }
  bool fresh(Continuation w) const {
    size_t k = position(w);
    if (k >= words.size() || words[k] != w)
      throw std::runtime_error("Missing candidate");
    return !seen[k];
  }
};

struct Choice {
  Id word = 0, next = 0, n = 0, row = 0, offset = 0, ties = 0;
  void write(std::ostream &out) const {
    out << ' ' << word << ' ' << next << ' ' << n << ' ' << row << ' ' << offset
        << ' ' << ties;
  }
};

Choice follow(Examples sample, const Options &options,
              const std::vector<uint8_t> &flags, bool bridge) {
  std::vector<Choice> offers;
  for (auto &s : sample) {
    Id w = s.near[2], z = s.near[3];
    if (!flags[w])
      continue;
    // (w, 0) tests whether w was ever seen at +1, regardless of +2.
    bool fresh = options.fresh({w, 0});
    if (bridge ? fresh || !flags[z] || !options.fresh({w, z}) : !fresh)
      continue;
    auto it = std::find_if(offers.begin(), offers.end(), [&](Choice &c) {
      return c.word == w && (!bridge || c.next == z);
    });
    if (it != offers.end())
      it->n++;
    else
      offers.push_back({w, z, 1, s.row, s.offset, 1});
  }
  Choice best;
  for (auto c : offers) {
    if (c.n > best.n)
      best = c;
    else if (c.n == best.n)
      best.ties++;
  }
  return best;
}

int main(int argc, char **argv) {
  if (argc != 3)
    throw std::runtime_error("Expected source and inventory");
  fs::path root(argv[2]);
  auto rows = boundaries(argv[1]);
  Inventory inv(root);
  auto forms = comparison(root);
  Samples samples(root, inv.form.size());
  auto flags = load<uint8_t>(root / "flags");
  std::vector<Options> options(inv.form.size());
  std::ifstream input(root / "donors");
  std::vector<std::pair<Id, Id>> requests;
  Id x, y;
  while (input >> x >> y) {
    if (x == y || x >= options.size() || y >= options.size())
      throw std::runtime_error("Invalid donor");
    requests.push_back({x, y});
    for (auto &s : samples[y]) {
      Id w = s.near[2], z = s.near[3];
      if (flags[w]) {
        options[x].words.push_back({w, 0});
        if (flags[z])
          options[x].words.push_back({w, z});
      }
    }
  }
  if (!input.eof())
    throw std::runtime_error("Missing requests");
  for (auto &a : options) {
    std::sort(a.words.begin(), a.words.end());
    a.words.erase(std::unique(a.words.begin(), a.words.end()), a.words.end());
    a.seen.resize(a.words.size());
  }
  scan(root, rows, [&](Id, Id, Id, Line line) {
    inv.all(line, [&](Id at, Id u) {
      if (options[u].words.empty())
        return;
      Id j = at + width(inv.form[u]);
      if (j < line.size())
        options[u].record({line[j], 0});
      if (j + 1 < line.size())
        options[u].record({line[j], line[j + 1]});
    });
  });
  auto out = create(root / "placement");
  for (auto [u, v] : requests) {
    bool eligible =
        strict(forms[u], forms[v]) && disjoint(samples[u], samples[v]);
    out << u << ' ' << v << ' ' << eligible;
    for (bool bridge : {false, true})
      follow(samples[v], options[u], flags, bridge).write(out);
    out << '\n';
  }
  out.close();
}
