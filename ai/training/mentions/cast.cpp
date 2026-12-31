#include "votes.hpp"

Choice ballot(PoolView sites, Request q, Method method, Id fallback) {
  Choice result{fallback, 0, 0, fallback, fallback};
  Id need = method == Caps ? q.caps : method == Initial ? 1 : q.fragment;
  Votes group;
  auto mark = [&](Id i) {
    if (method == Caps)
      return sites[i].caps;
    if (method == Rotated || method == ShiftedMulti)
      return sites[(i + 1) % sites.size()].lead;
    return sites[i].lead;
  };
  for (Id i = 0; i < sites.size(); i++)
    if (method == Pooled ||
        (mark(i) / Width + 1 == need &&
         (mark(i) || (method != Multi && method != ShiftedMulti))))
      group.push_back(i);
  if (group.size() < 2)
    return result;
  auto order = [&](Id a, Id b) {
    auto n = mark(a) % Width, m = mark(b) % Width;
    if (n != m)
      return n < m;
    return std::lexicographical_compare(
        sites[a].next.begin(), sites[a].next.begin() + n, sites[b].next.begin(),
        sites[b].next.begin() + n);
  };
  Id i = plurality(group, order);
  std::erase_if(group, [&](Id k) { return order(i, k) || order(k, i); });
  Id n = mark(i) % Width;
  if (group.size() < 2 || (n && !sites[i].next[n - 1]))
    return result;
  result = {i, n, Id(group.size()), column(sites, group), fallback};
  if (n) {
    group.clear();
    for (Id k = 0; k < sites.size(); k++) {
      if (std::equal(sites[i].next.begin(), sites[i].next.begin() + n,
                     sites[k].next.begin()))
        group.push_back(k);
    }
    result.words = column(sites, group);
  }
  return result;
}

Answers cast(PoolView sites, Request q) {
  Votes all(sites.size());
  std::iota(all.begin(), all.end(), 0);
  Answers result;
  result.direct = column(sites, all);
  result.whole = plurality(all, [&](Id a, Id b) {
    return std::lexicographical_compare(
        sites[a].next.begin(), sites[a].next.begin() + Horizon,
        sites[b].next.begin(), sites[b].next.begin() + Horizon);
  });
  for (Id i = 0; i < Total; i++)
    result.alternatives[i] = ballot(sites, q, Method(i), result.direct);
  return result;
}

int main(int argc, char **argv) {
  if (argc != 2)
    throw std::runtime_error("Expected a sample directory");
  std::string dir = argv[1];
  auto requests = read<Request>(dir + "/requests");
  auto sites = read<Site>(dir + "/sites");
  auto pools = read<Pool>(dir + "/pools");
  std::ofstream f(dir + "/cast", std::ios::binary);
  for (auto q : requests) {
    Answers y;
    if (q.group) {
      auto p = pools.at(q.group);
      y = cast(PoolView(sites).subspan(p.first, p.n), q);
    }
    f.write(reinterpret_cast<char *>(&y), sizeof(y));
  }
  f.close();
  if (!f)
    throw std::runtime_error("Incomplete output");
}
