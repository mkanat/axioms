// The shorter proposal may be useful relative to its own source, yet a
// poor reason to give up the longer article's continuation. Development
// checks on the amount dropped and the amount still shared.
#include "../shared.hpp"
#include "table.hpp"

namespace {
using namespace shorter;
struct Study : Scores {
  File<Result> raw, secondary;
  File<Written> guard;
  File<Literal> three;
  File<Reopened> opened;
  Spellings names;
  Study(Source s, Path path)
      : Scores(s), raw(name(s, "one", "all")),
        secondary(name(s, "three", "all")),
        guard(output(s) / "support" / (s.split + ".whole.replies")),
        three(s.table("literal", "three")),
        opened(path / (s.split + ".reopened")), names(s) {}

  void report(const Reopened &r, const Proposal &p, const Situation &q,
              bool prior, const Result &other, bool by_reply) {
    auto &d = p.d;
    auto &a = one[d.number], &b = three[d.number];
    Id move = a.width - b.width;
    bool few = move == 1;
    bool before = d.x + d.w + a.width <= q.cut;
    bool lead =
        std::equal(q.one.begin(), q.one.begin() + d.h, q.proposed.begin());
    bool enough = p.whole.pages > b.votes;
    bool twice = p.whole.varied();
    bool agree =
        other.moves() && aligned(other.pair, p.d) && other.chosen == q.proposed;
    bool varied = p.placement.varied();
    auto add = [&](const std::string &key, bool use) {
      if (use)
        table[(by_reply ? "reply." : "place.") + key].add(q, q.one, q.proposed);
    };
    add("all", varied);
    add("earlier", before);
    add("earlier_near", before && few);
    add("earlier_prefix", before && lead);
    add("earlier_both", before && few && lead);
    add("either_change", a.flags & 1);
    add("same_as_three", agree);
    add("carry", prior);
    if (!twice)
      return;
    auto test = [&](const std::string &key, bool use) {
      if (use)
        add("full." + key, true);
    };
    test("all", true);
    test("known", !q.unknown);
    test("unknown", q.unknown);
    test("prior", prior);
    test("new", !prior);
    test("cross", !before);
    test("before", before);
    test("near", few);
    test("two", move == 2);
    test("several", move > 2);
    test("three", agree);
    test("lead", lead);
    test("enough", enough);
    test("both", lead && enough);
    test("tie", a.flags & 1);
    test("new_near", !prior && few);
    test("lead_near", lead && few);
    test("enough_near", enough && few);
    test("three_near", agree && few);
    test("long", a.width >= 10);
    test("short", a.width <= 6);
    test("few", b.n <= 6);
    test("many", b.n > 6);
    test("majority", p.whole.pages * 2 > b.n);
    test("three_articles", p.whole.pages >= 3);
    test("majority_new", !prior && p.whole.pages * 2 > b.n);
    test("majority_earlier", before && p.whole.pages * 2 > b.n);
    test("earlier_three", before && agree);
    test("earlier_lead", before && lead);
    test("earlier_enough", before && enough);
    test("earlier_near", before && few);
    test("boundary", boundary(d));
    test("earlier_boundary", before && boundary(d));
    test("new_boundary", !prior && boundary(d));
    test("nonmajority", p.whole.pages * 2 <= b.n);
    test("competes", p.whole.pages > a.votes);
    test("majority_marked", p.whole.pages * 2 > r.articles);

    if (!before || !lead)
      return;
    auto text = q.training;
    Id start = a.whole + 1 + d.h, after = d.p + d.h + d.v + 1;
    Id needed = std::max<int>(1, int(horizon) - d.h - d.w);
    bool change = false, edge = false, tail = false, back = false;
    for (Id v = 1; v <= 5 && text[start + v - 1]; ++v) {
      auto phrase = text.subspan(start, v);
      if (!names.letter(phrase.front()) || !names.letter(phrase.back()) ||
          !std::ranges::any_of(phrase,
                               [&](Id x) { return names.special(x); }) ||
          std::ranges::equal(phrase, q.x()))
        continue;
      change = true;
      if (text[after] != text[start + v])
        continue;
      edge = true;
      Id n = 0;
      while (n < needed && text[after + n] == text[start + v + n]) {
        if (!text[after + n++]) {
          n = needed;
          break;
        }
      }
      if (n == needed)
        tail = true;
      Id cut = a.whole + 1 - a.width;
      for (Id j = cut; j > 1 && text[j - 1]; --j)
        if (j - 1 + v <= cut &&
            std::ranges::equal(text.subspan(j - 1, v), phrase))
          back = true;
    }
    test("shared_change", change);
    test("shared_edge", edge);
    test("shared_tail", tail);
    test("shared_back", back);
    test("shared_near", few);
    test("shared_more", enough);
    test("shared_three", agree);
    test("shared_majority", p.whole.pages * 2 > b.n);
    test("shared_short", a.width <= 6);
    test("shared_same_width", d.w == d.v);
  }

  void run() {
    Id k = 0, j = 0, l = 0;
    for (auto &r : opened.view()) {
      auto i = r.by_place.d.number;
      while (j < guard.size() && guard[j].number < i)
        ++j;
      if (j < guard.size() && guard[j].number == i)
        continue;
      if (!r.by_place.placement.varied() && !r.by_reply.placement.varied())
        continue;
      while (k < raw.size() && raw[k].pair.number < i)
        ++k;
      while (l < secondary.size() && secondary[l].pair.number < i)
        ++l;
      require(secondary[l].pair.number == i, "Missing original Three vote");
      bool active = k < raw.size() && raw[k].pair.number == i && raw[k].moves();
      for (auto p : {&r.by_place, &r.by_reply})
        if (p->placement.varied())
          report(r, *p, read(p->d), active, secondary[l], p == &r.by_reply);
    }
    show();
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 4 && std::string(argv[2]) == "dev", "Development only");
  Study({argv[1], argv[2]}, argv[3]).run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
