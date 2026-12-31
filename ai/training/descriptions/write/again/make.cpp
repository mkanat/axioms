#include "../channel.hpp"
#include "round.hpp"

namespace {
using namespace again;
struct Page {
  Source site;
  Result proposal;
  Page(Source a, const Data &data, Span p)
      : site(a), proposal(p, data.prose(a.page), data.description(a.page)) {}
  Written reply(Id m) const { return {proposal.answers[m], site.page}; }
};

struct Vote {
  std::vector<Page> pages;
  Id active = 0, altered = 0, late = 0, long_only = 0, prior = missing,
     extra = missing;
  Vote(const Data &data, Span paragraph) {
    auto group = align(data, paragraph);
    for (auto &s : group) {
      if (s.width < group.front().width)
        break;
      Id k = pages.size();
      auto &p = pages.emplace_back(s, data, paragraph).proposal;
      active += p.n > 0;
      if (p.answers[initial] != p.answers[repeat]) {
        ++altered;
        late += p.depth > 1;
        if (prior == missing)
          prior = k;
      }
      if (p.answers[helper] != p.answers[repeat]) {
        ++long_only;
        if (extra == missing)
          extra = k;
      }
    }
  }
  Id winner(Id m) const {
    std::map<Seq, Id> count;
    for (auto &p : pages)
      ++count[p.proposal.answers[m]];
    Id chosen = missing, best = 0;
    for (Id j = 0; j < pages.size(); ++j)
      if (Id n = count.at(pages[j].proposal.answers[m]); n > best) {
        best = n;
        chosen = j;
      }
    return chosen;
  }
  void issue(const Written &fallback) const {
    std::array<Id, methods> winner_at{};
    for (Id i = 0; i < methods; ++i)
      winner_at[i] = winner(i);
    auto get = [&](Id k, Id m) {
      return k == missing ? fallback : pages[k].reply(m);
    };
    auto depth = [&](Id k) {
      return k == missing ? 0 : pages[k].proposal.depth;
    };
    auto a = winner_at[initial], b = winner_at[repeat], h = winner_at[helper];
    std::cout << pages.size() << ' ' << active << ' ' << altered << ' ' << late
              << ' ' << long_only << ' ' << depth(a) << ' ' << depth(b) << ' '
              << depth(prior) << ' ' << Id(a != b);
    for (Id i = 0; i < methods; ++i)
      emit(labels[i], get(winner_at[i], i));
    emit("origin", get(b, initial));
    emit("after", get(a, repeat));
    emit("early_old", get(prior, initial));
    emit("early_new", get(prior, repeat));
    emit("helper_old", get(extra, repeat));
    emit("helper_new", get(extra, helper));
    emit("helper_origin", get(h, repeat));
    std::cout << std::endl;
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 2, "Expected training index");
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  Data data(argv[1]);
  Written common = Literal(data).ask({}).largest;
  Request q;
  while (q.read()) {
    require(q.known.empty(), "Use paragraph alone");
    Vote(data, q.prompt).issue(common);
  }
  require(std::cin.eof(), "Request error");
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
