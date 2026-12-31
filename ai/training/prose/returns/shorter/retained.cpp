// Compare using the complete shorter vote with carrying only its choice
// of position back to the longer origin.
#include "carry.hpp"
#include "table.hpp"

namespace {
using namespace shorter;
struct Study : Scores {
  File<Result> raw;
  File<Written> guard;
  File<Literal> three;
  File<Reopened> opened;
  File<Carried> carried;
  Study(Source s, Path path)
      : Scores(s), raw(name(s, "one", "all")),
        guard(output(s) / "support" / (s.split + ".whole.replies")),
        three(s.table("literal", "three")),
        opened(path / (s.split + ".reopened")),
        carried(path / (s.split + ".carried")) {}

  void report(const Proposal &p, const Pair &d, const std::string &name,
              const Result *active, bool witnessed) {
    auto q = read(d);
    auto &a = one[d.number], &b = three[d.number];
    bool near = a.width - b.width == 1;
    Reply shorter = spell(moved(q.training, p.d), q.row.first(q.cut));
    bool agrees = shorter == q.proposed;
    bool same_lead =
        std::equal(shorter.begin(), shorter.begin() + d.h, q.proposed.begin());
    bool same_edge = q.training[p.d.p + 1 + p.d.h + p.d.v] ==
                     q.training[d.p + 1 + d.h + d.v];
    bool same_original = active && active->chosen == q.proposed;
    auto add = [&](const std::string &key, bool ok) {
      if (ok)
        table[name + key].add(q, q.one, q.proposed);
    };
    add("all", true);
    add("near", near);
    add("equal", d.w == d.v);
    add("original", same_original);
    add("new", !active);
    add("other", active && !same_original);
    add("agrees", agrees);
    add("differs", !agrees);
    add("lead_edge", same_lead && same_edge);
    add("whole", p.whole.varied());
    add("stable", p.whole.pages > b.votes);
    add("single", a.n == 1);
    add("tie", a.flags & 1);
    add("same_y", std::ranges::equal(q.y(), q.training.subspan(p.d.y, p.d.v)));
    add("repeated", witnessed);
    add("not_repeated", !witnessed);
    add("new_near", !active && near);
    add("new_agrees", !active && agrees);
    add("new_whole", !active && p.whole.varied());
    add("new_stable", !active && p.whole.pages > b.votes);
    add("new_tie", !active && (a.flags & 1));
    add("clear", q.clear);
    table[name + "vs_shorter"].add(q, shorter, q.proposed);
  }

  void run() {
    Id k = 0, j = 0, l = 0;
    for (auto &r : opened.view()) {
      auto i = r.by_place.d.number;
      if (!r.by_place.placement.varied() && !r.by_reply.placement.varied())
        continue;
      auto &a = carried[l++];
      require(a.number == i, "Missing carried placement");
      while (j < guard.size() && guard[j].number < i)
        ++j;
      if (j < guard.size() && guard[j].number == i)
        continue;
      while (k < raw.size() && raw[k].pair.number < i)
        ++k;
      const Result *active =
          k < raw.size() && raw[k].pair.number == i && raw[k].moves() ? &raw[k]
                                                                      : nullptr;
      for (auto p : {&r.by_place, &r.by_reply}) {
        if (!p->placement.varied())
          continue;
        bool reply = p == &r.by_reply;
        auto &c = reply ? a.reply : a.place;
        std::string prefix = reply ? "reply." : "place.";
        if (c.earlier.p)
          report(*p, c.earlier, prefix + "literal.", active, true);
        if (!c.earlier.p && c.other.p)
          report(*p, c.other, prefix + "other.", active, true);
        if (c.widths == 1)
          report(*p, c.shape(p->d, one[i].whole), prefix + "interval.", active,
                 c.earlier.p);
      }
    }
    require(l == carried.size(), "Unused carried placements");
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
