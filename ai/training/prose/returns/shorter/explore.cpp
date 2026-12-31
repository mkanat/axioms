// Development summaries for the separate pieces of evidence.
#include "../fixed/evidence.hpp"
#include "table.hpp"

namespace {
using namespace shorter;
constexpr std::array<const char *, tests> names{
    "place",    "lead",     "frame",      "gap",        "edge",
    "longer",   "fit",      "Y",          "Yframe",     "X",
    "adjacent", "reversed", "loose_edge", "loose_frame"};
struct Study : Scores {
  Source source;
  Path directory;
  File<Written> guard;
  Study(Source s, Path path)
      : Scores(s), source(s), directory(path),
        guard(output(s) / "support" / (s.split + ".whole.replies")) {}
  void marked() {
    auto &s = source;
    File<Result> raw(name(s, "one", "all"));
    File<Report> support(output(s) / "support" / (s.split + ".whole"));
    File<fixed::Record> standalone(output(s) / "fixed" /
                                   (s.split + ".whole.facts"));
    File<Record> facts(directory / (s.split + ".facts"));
    Id j = 0, k = 0;
    for (auto &a : raw.view()) {
      if (!a.moves())
        continue;
      auto &d = a.pair;
      auto &v = facts[j].visible, &w = facts[j].shifted;
      auto &counts = standalone[j].support;
      bool accepted = allow(d, support[j]);
      require(support[j].number == d.number && facts[j].number == d.number &&
                  standalone[j].number == d.number,
              "Unpaired evidence");
      ++j;
      auto q = read(d);
      require(a.chosen == q.proposed && a.literal == q.one,
              "Changed original decision");
      auto add = [&](const std::string &key, bool condition = true) {
        if (condition)
          table[key].add(q, q.one, a.chosen);
      };
      add("raw");
      bool fixed = counts[fixed::F] && counts[fixed::Y] > counts[fixed::X];
      if (accepted) {
        require(guard[k].number == d.number && guard[k].proposal == a.chosen,
                "Guard mismatch");
        ++k;
        add("guard");
        add("guard_visible", v.has(lead));
        add("guard_shift", w.has(lead));
        add("guard_neither", !v.has(lead) && !w.has(lead));
        add("guard_original", w.has(original) && !w.has(lead));
        add("guard_fixed", fixed);
        continue;
      }
      add("unaccepted");
      for (Id l = 0; l < tests; ++l) {
        auto t = Test(l);
        for (auto f : {&v, &w}) {
          if (!f->has(t))
            continue;
          auto text = std::string(f == &v ? "visible." : "shifted.") + names[l];
          add(text);
          add(text + ".varied", (*f)[t].varied());
          add(text + ".clear", !fixed);
          add(text + ".single", one[d.number].n == 1);
          add(text + ".equal", d.v == d.w);
          add(text + ".ground", f == &v || d.h < 3);
          add(text + ".without_Y", !f->has(original));
          add(text + ".more", (*f)[t].pages > (*f)[original].pages);
        }
      }
      add("both_lead", v.has(lead) && w.has(lead));
      add("either_lead", v.has(lead) || w.has(lead));
      add("either_edge", v.has(edge) || w.has(edge));
      add("both_edge", v.has(edge) && w.has(edge));
      add("either_frame", v.has(frame) || w.has(frame));
      add("both_frame", v.has(frame) && w.has(frame));
      add("neither", !v.has(lead) && !w.has(lead));
      add("unaccepted_fixed", fixed);
      add("unaccepted_free", !fixed);
      add("literal_beaten", a.chosen != a.literal && a.literal != q.donor());
    }
    require(j == facts.size() && j == support.size() &&
                j == standalone.size() && k == guard.size(),
            "Extra evidence");
    show();
  }

  void opened() {
    auto &s = source;
    File<Result> raw(name(s, "one", "all")), all(name(s, "three", "all"));
    File<Literal> three(s.table("literal", "three"));
    File<Reopened> list(directory / (s.split + ".reopened"));
    Id k = 0, m = 0, z = 0;
    for (auto &r : list.view()) {
      Id i = r.by_place.d.number;
      while (k < guard.size() && guard[k].number < i)
        ++k;
      bool accepted = k < guard.size() && guard[k].number == i;
      while (m < raw.size() && raw[m].pair.number < i)
        ++m;
      bool active = m < raw.size() && raw[m].pair.number == i && raw[m].moves();
      while (z < all.size() && all[z].pair.number < i)
        ++z;
      require(all[z].pair.number == i, "Missing Three ballot");
      for (auto p : {&r.by_place, &r.by_reply}) {
        auto &d = p->d;
        auto q = read(d);
        auto base = accepted ? guard[k].proposal : q.one;
        auto add = [&](const std::string &key, bool yes = true) {
          if (yes)
            table[(p == &r.by_place ? "place." : "reply.") + key].add(
                q, base, q.proposed);
        };
        add("all");
        if (accepted) {
          add("guard");
          add("guard_varied", p->placement.varied());
          continue;
        }
        add("open");
        add("single_page", p->placement.pages == 1);
        add("many_pages", p->placement.pages > 1);
        add("same_Z", p->placement.pages > 1 && !p->placement.varied());
        add("same_reply_Z", p->whole.pages > 1 && !p->whole.varied());
        add("varied", p->placement.varied());
        add("whole", p->whole.varied());
        add("boundary", boundary(d));
        add("both", d.joined() && d.start());
        add("joined", d.joined());
        add("start", d.start());
        add("all_place", r.places == 1);
        add("one_vote", r.sites == 1);
        add("no_mark", !active);
        if (!p->placement.varied())
          continue;
        bool inside = d.x + d.w + one[i].width > q.cut;
        add("new_return", !active);
        add("new_extension", !active && inside);
        add("new_preceding", !active && !inside);
        add("replace_mark", active);
        add("new_three", !all[z].moves());
        add("whole_new_return", !active && p->whole.varied());
        add("varied_crosses", inside);
        add("varied_before", !inside);
        add("varied_boundary", boundary(d));
        add("varied_equal", d.w == d.v);
        add("varied_majority", p->placement.pages * 2 > r.articles);
        add("varied_only_place", r.places == 1);
        add("varied_interior", !d.start() && !d.joined());
        add("varied_clear", q.clear);
        add("varied_single", one[i].n == 1);
        add("varied_near", one[i].width == three[i].width + 1);
        add("varied_unequal", d.w != d.v);
        add("varied_width", three[i].width > 3);
        add("varied_3_placed", p->placement.pages >= 3);
        add("varied_3_whole", p->whole.pages >= 3);
        auto compare = [&](std::string key, Reply a) {
          table[(p == &r.by_place ? "place." : "reply.") + key].add(q, a,
                                                                    q.proposed);
        };
        compare("vs_donor", q.donor());
        compare("vs_Three", all[z].literal);
        compare("vs_Three_marked", all[z].moves() ? all[z].chosen : q.one);
      }
    }
    show();
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5,
          "Expected base, split, output directory and marked|opened");
  Source s{argv[1], argv[2]};
  require(s.split == "dev", "Exploration is for development only");
  Study run(s, argv[3]);
  if (std::string(argv[4]) == "marked")
    run.marked();
  else
    run.opened();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
