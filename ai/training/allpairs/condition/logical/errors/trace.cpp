// Use the frozen engine's occurrence index, matching rules and tie order.
#include "engine.hpp"

Mask first_bit(Mask x) { return x & -x; }

void trace(Corpus &c, const Prompt &q, int gold) {
  c.align(q);
  std::unordered_map<Mask, int> ids;
  std::vector<Group> groups;
  std::vector<int> best;
  int longest = 0;
  Mask left = first_bit(q.left), right = first_bit(q.right);
  if (!left || !right)
    throw std::runtime_error("expected internal gap");
  Mask both = left | right;
  bool bridge = false;
  for (int i : c.touched) {
    Mask m = c.matches[i];
    auto [entry, fresh] = ids.emplace(m, static_cast<int>(groups.size()));
    if (fresh)
      groups.push_back(Group{m});
    groups[entry->second].add(i, c.seats[i]);
    int score = run(q.left, m) + run(q.right, m);
    if (score > longest) {
      longest = score;
      best.clear();
    }
    if (longest && score == longest)
      best.push_back(i);
    bridge |= (m & both) == both;
  }
  int near = longest ? vote(best, c.seats, c.votes) : c.global;
  std::unordered_map<int, int> counts;
  int example = infinity;
  Mask used = 0;
  bool joint = false;
  for (int i : best) {
    int w = c.seats[i].word;
    ++counts[w];
    if (w == near) {
      example = std::min(i, example);
      used |= c.matches[i];
      joint |= (c.matches[i] & both) == both;
    }
  }
  int ties = 0;
  for (auto [w, n] : counts)
    ties += n == counts.at(near);
  Choice one =
      examine(groups, static_cast<int>(c.touched.size()) < c.total).one;
  std::cout << ' ' << near << ' ' << one.word << ' ' << longest << ' '
            << best.size() << ' ' << counts.size() << ' ' << ties << ' '
            << (counts.contains(gold)) << ' ' << bridge << ' '
            << (joint ? 3 : std::popcount(used & both)) << ' '
            << (example == infinity ? -1 : example) << ' ' << one.docs << ' '
            << one.path << ' ' << (one.word ? one.first : -1);
  for (int w : {near, one.word, gold}) {
    Mask seen = 0;
    bool together = false;
    for (int i : c.touched) {
      if (c.seats[i].word != w)
        continue;
      Mask m = c.matches[i] & both;
      seen |= m;
      together |= m == both;
    }
    std::cout << ' '
              << (together ? 4
                           : (seen & left ? 1 : 0) + (seen & right ? 2 : 0));
  }
  std::cout << '\n';
  for (int i : c.touched)
    c.matches[i] = 0;
  c.touched.clear();
}

int main(int argc, char **argv) {
  if (argc != 2)
    return 2;
  std::ifstream file(argv[1]);
  Corpus c(file);
  std::string row;
  while (std::getline(std::cin, row)) {
    int gold, id;
    std::istringstream in(row);
    if (!(in >> gold >> id))
      return 3;
    std::cout << id;
    trace(c, Prompt(in), gold);
  }
}
