// Keep the archive private to one live session. Each request supplies only
// the two visible Mass sequences, with no previous or later request state.
#include "search.hpp"
#include <iostream>

namespace {
using namespace move_order;

void require(bool ok, const char *message) {
  if (!ok)
    throw std::runtime_error(message);
}

Words sequence() {
  int n;
  require(bool(std::cin >> n) && n >= 0 && n <= 1000000, "Bad word count");
  Words out(n);
  for (auto &w : out)
    require(bool(std::cin >> w) && w > 0, "Invalid Mass");
  return out;
}

void learn(Archive &archive) {
  while (true) {
    int id;
    require(bool(std::cin >> id), "Missing example");
    if (id == -1)
      break;
    require(id >= 0 && id <= int(archive.paragraphs.size()), "Unknown passage");
    if (id == int(archive.paragraphs.size()))
      archive.paragraphs.push_back(sequence());
    archive.examples.push_back({id, sequence(), sequence()});
  }
  archive.build();
  std::cout << archive.paragraphs.size() << ' ' << archive.examples.size()
            << ' ' << archive.absent << ' ' << archive.multiple << ' '
            << archive.shifted << ' ' << archive.direct_sites << ' '
            << archive.shuffled_sites << std::endl;
}

void display(Pair x) {
  for (auto r : {x.a, x.b})
    std::cout << ' ' << r.q << ' ' << r.p << ' ' << r.width;
}

void show(const Ballot &b) {
  auto r = b.result();
  if (!r.active()) {
    std::cout << " -1";
    return;
  }
  auto &o = r.choice;
  const auto &s = *o.source;
  std::cout << ' ' << o.f.at << ' ' << o.f.width;
  for (int i : o.rank)
    std::cout << ' ' << i;
  std::cout << ' ' << r.elected << ' ' << r.ties << ' ' << r.best;
  display(o.anchors);
  std::cout << ' ' << o.paragraph << ' ' << s.example << ' ' << s.f.at << ' '
            << s.f.width;
  display(s.anchors);
}

void reply(const Archive &a, Row p, Row q) {
  Elections e(a, {p, q});
  e.run();
  std::cout << e.pairs_seen << ' ' << e.both << ' ' << e.distinct;
  for (auto c : {&e.balanced, &e.unique})
    std::cout << ' ' << c->direct.eligible << ' ' << c->opposite.eligible;
  for (auto ballot :
       {&e.cross, &e.same, &e.changed, &e.flipped, &e.ignored, &e.mirror,
        &e.positions, &e.literal, &e.stretch, &e.shuffle,
        &e.balanced.direct.first, &e.balanced.opposite.first,
        &e.balanced.direct.last, &e.balanced.opposite.last,
        &e.unique.direct.first, &e.unique.opposite.first, &e.unique.direct.last,
        &e.unique.opposite.last})
    show(*ballot);
  std::cout << std::endl;
}
} // namespace

int main() {
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  try {
    Archive a;
    learn(a);
    while (std::cin >> std::ws && std::cin.peek() != EOF) {
      auto p = sequence(), q = sequence();
      reply(a, p, q);
    }
  } catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
  }
}
