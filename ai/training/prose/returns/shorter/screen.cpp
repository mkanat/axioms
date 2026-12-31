// Development comparisons from the reciprocal counts.
#include "../fixed/evidence.hpp"
#include "reverse.hpp"
#include "table.hpp"

namespace {
using namespace shorter;
struct Cases {
  const Amounts &m;
  const Facts &a;
  bool supported() const { return m[back] > 0; }
  bool fixed() const { return m[left_y] > 0; }
  bool ahead() const { return m[back] > m[left_y]; }
  bool usual() const { return m[back] * 2 > m[ready]; }
  bool common() const { return m[back] * 2 > m[opportunity]; }
  bool only() const { return supported() && m[back] == m[ready]; }
  bool rare() const { return supported() && m[back] * 10 <= m[ready]; }
  bool varied() const { return a[lead].varied(); }
};

struct Study : Scores {
  File<Result> proposals;
  File<Report> reports;
  File<fixed::Record> outside;
  File<Record> facts;
  File<Reverse> reverse;

  Study(Source s, Path directory)
      : Scores(s), proposals(name(s, "one", "all")),
        reports(output(s) / "support" / (s.split + ".whole")),
        outside(output(s) / "fixed" / (s.split + ".whole.facts")),
        facts(directory / (s.split + ".facts")),
        reverse(directory / (s.split + ".reverse")) {}

  void run() {
    Id k = 0;
    for (auto &r : proposals.view()) {
      if (!r.moves())
        continue;
      auto i = k++;
      auto &d = r.pair;
      auto &a = facts[i];
      auto &b = reverse[i];
      auto &s = outside[i].support;
      require(a.number == d.number && b.number == d.number &&
                  reports[i].number == d.number &&
                  outside[i].number == d.number,
              "Mismatched evidence");
      if (allow(d, reports[i]))
        continue;
      auto q = read(d);
      auto add = [&](const std::string &key, bool ok) {
        if (ok)
          table[key].add(q, q.one, q.proposed);
      };
      bool familiar = s[fixed::F] && s[fixed::Y] > s[fixed::X];
      Cases v{b.visible, a.visible}, w{b.shifted, a.shifted};
      for (auto p : {&v, &w}) {
        auto &m = p->m;
        auto &f = p->a;
        require(m[back] == f[lead].pages, "Missing reverse count");
        if (!p->supported())
          continue;
        auto group = [&](const std::string &label, bool ok) {
          add((p == &v ? "v." : "s.") + label, ok);
        };
        bool dgap = m[tied_back] > m[tied_y];
        bool unfixed = !p->fixed();
        group("any", true);
        group("one", m[ready] == 1);
        group("prior", p->fixed());
        group("no_prior", unfixed);
        group("no_prior_fixed", unfixed && familiar);
        group("no_prior_free", unfixed && !familiar);
        group("no_prior_varied", unfixed && p->varied());
        group("no_prior_ground", unfixed && d.h < 3);
        group("no_prior_one", unfixed && one[d.number].n == 1);
        group("no_prior_equal", unfixed && d.v == d.w);
        group("no_prior_edge", unfixed && f.has(edge));
        group("no_prior_frame", unfixed && f.has(frame));
        group("no_prior_rare", unfixed && p->rare());
        group("no_prior_usual", unfixed && p->usual());
        group("ahead", p->ahead());
        group("ahead_usual", p->ahead() && p->usual());
        group("ahead_edge", p->ahead() && f.has(edge));
        group("ahead_varied", p->ahead() && p->varied());
        group("ahead_more", p->ahead() && m[back] > m[elsewhere]);
        group("ahead_few", p->ahead() && m[back] * 10 > m[ready]);
        group("ahead_free", p->ahead() && !familiar);
        group("behind", !p->ahead());
        group("usual", p->usual());
        group("rare", p->rare());
        group("minor", !p->rare() && !p->usual());
        group("usual_varied", p->usual() && p->varied());
        group("usual_one", p->usual() && one[d.number].n == 1);
        group("common", p->common());
        group("only", p->only());
        group("always_multiple", p->only() && p->varied());
        group("gap", dgap);
        group("gap_multiple", dgap && f[gap].varied());
        group("gap_usual", dgap && m[tied_back] * 2 > m[tied_gap]);
        group("gap_fewer", m[tied_y] > m[tied_back]);
        group("elsewhere", m[elsewhere] >= m[back]);
        group("near", m[nearby] >= m[back]);
        group("immediate", !d.h);
        group("after", d.h >= 3);
        group("some", d.h && d.h < 3);
      }
      add("either_ahead", v.ahead() || w.ahead());
      add("either_usual", v.usual() || w.usual());
      add("both_ahead", v.ahead() && w.ahead());
      add("either_clean",
          (v.supported() && !v.fixed()) || (w.supported() && !w.fixed()));
      add("both_clean",
          v.supported() && !v.fixed() && w.supported() && !w.fixed());
      add("shift_after", !v.supported() && w.ahead());
      add("shift_usual", !v.supported() && w.usual());
      add("cross", v.ahead() && w.fixed());
      add("split", v.fixed() && w.ahead());
    }
    require(k == facts.size() && k == reverse.size(), "Unused evidence");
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
