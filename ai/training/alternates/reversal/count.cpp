// Every direct occurrence, even at the end of a longer name, disqualifies
// a proposed new exchange. Choose literal replies to the same visible opening.
#include "../units.hpp"

struct Event {
  Id x, first, second, page;
  auto operator<=>(const Event &) const = default;
};

struct Record {
  Id longest = 0, all = 0, seen = 0, folded = 0;
  Id first = 0, second = 0, count = 0, ties = 0;
  Id target = UINT32_MAX;

  void vote(Event e, Id pages) {
    if (pages > count) {
      first = e.first;
      second = e.second;
      count = pages;
      ties = 1;
    } else if (count == pages)
      ties++;
  }
};

Form remap(Form k, const Text &folded) {
  for (auto &token : k)
    if (token) {
      token = folded[token];
      if (!token)
        throw std::runtime_error("Missing inventory word");
    }
  return k;
}

int main(int argc, char **argv) {
  if (argc != 5)
    throw std::runtime_error("Expected articles, tables and two marks");
  auto rows = boundaries(argv[1]);
  fs::path root(argv[2]), dir = root / "reversal";
  Id before = std::stoul(argv[3]), after = std::stoul(argv[4]);
  Inventory inv(root);
  auto folded = load<Id>(dir / "folded");
  if (folded.size() != inv.single.size())
    throw std::runtime_error("Expected one number per symbol");
  std::vector<Record> result(inv.form.size());
  std::ifstream prior(root / "layout/opposite");
  std::unordered_map<Form, Text, FormHash> origins;
  std::vector<Form> desired(result.size());
  Id role, x, y, n, m, a;
  int b;
  while (prior >> role >> x >> y >> n >> m >> a >> b) {
    if (role != 1)
      continue;
    result.at(x).target = y;
    origins[remap(inv.form[x], folded)].push_back(x);
    desired[x] = remap(inv.form[y], folded);
  }
  if (!prior.eof() || origins.empty())
    throw std::runtime_error("Missing exchange candidates");

  std::vector<Event> events;
  Total openings = 0;
  scan(root, rows, [&](Id page, Id, Id, Line words) {
    for (Id p = 0; p < words.size(); p++) {
      if (words[p] != before)
        continue;
      openings++;
      if (!p)
        continue;
      // The closing mark must immediately follow one to three alphabetic
      // words to be an instance of any of these proposed exchanges.
      Form target{}, reduced{};
      bool closed = false;
      for (Id j = 0; j < 3 && p + j + 2 < words.size(); j++) {
        target[j] = words[p + 1 + j];
        reduced[j] = folded[target[j]];
        if (!reduced[j])
          break;
        if (words[p + 2 + j] == after) {
          closed = true;
          break;
        }
      }
      Id longest = UINT32_MAX;
      for (Id len = 1; len <= std::min(p, 3u); len++) {
        Form left{}, changed{};
        for (Id j = 0; j < len; j++) {
          left[j] = words[p - len + j];
          changed[j] = folded[left[j]];
        }
        if (!changed[0])
          break;
        if (closed) {
          auto it = origins.find(changed);
          if (it != origins.end())
            for (Id id : it->second)
              result[id].folded += desired[id] == reduced;
        }
        Id u = UINT32_MAX;
        if (len == 1)
          u = inv.single[left[0]];
        else if (auto it = inv.multi.find(left); it != inv.multi.end())
          u = it->second;
        if (u == UINT32_MAX)
          continue;
        auto &r = result[u];
        r.all++;
        if (closed && r.target != UINT32_MAX && inv.form[r.target] == target)
          r.seen++;
        longest = u;
      }
      if (longest != UINT32_MAX) {
        result[longest].longest++;
        events.push_back({longest, p + 1 < words.size() ? words[p + 1] : 0,
                          p + 2 < words.size() ? words[p + 2] : 0, page});
      }
    }
  });

  std::sort(events.begin(), events.end());
  for (size_t i = 0; i < events.size();) {
    auto start = events[i];
    Id last = UINT32_MAX, pages = 0;
    do {
      Id p = events[i].page;
      pages += p != last;
      last = p;
      i++;
    } while (i < events.size() && events[i].x == start.x &&
             events[i].first == start.first &&
             events[i].second == start.second);
    result[start.x].vote(start, pages);
  }
  auto out = create(dir / "direct");
  for (Id i = 0; i < result.size(); i++) {
    auto r = result[i];
    if (r.seen > r.folded || r.seen > r.all || r.longest > r.all ||
        bool(r.longest) != bool(r.count))
      throw std::runtime_error("Inconsistent opening totals");
    out << i << ' ' << r.longest << ' ' << r.all << ' ' << r.seen << ' '
        << r.folded << ' ' << r.first << ' ' << r.second << ' ' << r.count
        << ' ' << r.ties << '\n';
  }
  std::cout << openings << " openings " << events.size()
            << " with an eligible spelling\n";
}
