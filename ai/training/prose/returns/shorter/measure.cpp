// The scored set consists of the additional proposals only. On these
// questions the One and prior supported writers give the same answer.
#include "../controls.hpp"
#include "proposal.hpp"
#include "table.hpp"
#include <set>

namespace {
using namespace shorter;
constexpr std::array<std::string_view, number_origins> labels{"longer",
                                                              "shorter"};

struct Balance {
  Id n = 0, gains = 0, losses = 0;
  int net() const { return int(gains) - int(losses); }
  void add(const Situation &q) {
    ++n;
    gains += q.proposed == q.truth;
    losses += q.one == q.truth;
  }
};

struct Clusters {
  using Key = std::vector<Id>;
  std::map<std::string, std::map<Key, Balance>> effect;
  void add(const std::string &label, const Key &k, const Situation &q) {
    effect[label][k].add(q);
  }
  void report(Path path) const {
    std::ofstream out(path);
    out.exceptions(std::ios::failbit | std::ios::badbit);
    out << "group\tn\tclusters\tup\tdown\tmost_cases\tgain6\tloss6\tnet6"
           "\tmin_net\tmax_net\tnet_without_best\tnet_without_ten_best\n";
    for (auto &[name, cases] : effect) {
      Balance total;
      Id up = 0, down = 0, max_n = 0;
      std::vector<int> changes;
      for (auto &[_, b] : cases) {
        total.n += b.n;
        total.gains += b.gains;
        total.losses += b.losses;
        up += b.net() > 0;
        down += b.net() < 0;
        max_n = std::max(max_n, b.n);
        changes.push_back(b.net());
      }
      std::ranges::sort(changes, std::greater{});
      int best = total.net() - changes.front(), ten = total.net();
      for (Id i = 0; i < 10 && i < changes.size() && changes[i] > 0; ++i)
        ten -= changes[i];
      out << name;
      for (auto v : {total.n, Id(cases.size()), up, down, max_n, total.gains,
                     total.losses})
        out << '\t' << v;
      for (auto v : {total.net(), changes.back(), changes.front(), best, ten})
        out << '\t' << v;
      out << '\n';
    }
    out.close();
  }
};

struct First {
  std::set<Id> page, donor;
  std::set<Wide> position;
  std::set<Clusters::Key> pattern;
  std::set<Reply> reply;
};

struct Review : Scores {
  File<Literal> three;
  File<Id> source_pages;
  File<Written> prior, issued;
  File<Addition> additions, independent;
  File<Exposure> presence;
  Clusters clusters;
  std::map<std::string, First> seen;

  Review(Source s, Path stem)
      : Scores(s), three(s.table("literal", "three")),
        source_pages(s.dir() / "train" / "pages"),
        prior(output(s) / "support" / (s.split + ".whole.replies")),
        issued(stem.string() + ".replies"),
        additions(stem.string() + ".additions"),
        independent(stem.string() + ".independent"),
        presence(stem.string() + ".exposure") {}

  void flags(const std::string &label, const Situation &q, const Addition &a) {
    auto add = [&](const std::string &name, bool yes) {
      if (yes)
        table[label + "." + name].add(q, q.one, q.proposed);
    };
    auto m = a.flags;
    if (a.origin == longer_choice) {
      add("frame_agrees", m & 1);
      add("edge_supported", m & 2);
      add("fixed_Y", m & 4);
      add("majority", m & 8);
      add("same_distance", m & 16);
      add("varied_evidence", m & 32);
      add("one_vote", m & 64);
      bool direct = (m & 3) && !(m & 4), reciprocal = m & 24;
      add("direct", direct);
      add("reciprocal", reciprocal);
      add("direct_only", direct && !reciprocal);
      add("reciprocal_only", reciprocal && !direct);
      add("both_routes", direct && reciprocal);
    } else {
      add("drop_one", m & 1);
      add("X_before", m & 2);
      add("X_overlaps", !(m & 2));
      add("common_prefix", m & 4);
      add("majority", m & 8);
      add("prior_mark", m & 16);
      add("no_prior_mark", m & 32);
      add("before_shared", m & 64);
      add("near_only", (m & 1) && !(m & 64));
      add("shared_only", (m & 64) && !(m & 1));
    }
    add("common", m & 128);
  }

  void describe(const std::string &label, const Situation &q, Id position,
                Id donor, const Exposure &e, const Addition &a) {
    auto &d = q.d;
    Id i = d.number;
    auto key = [&](const std::string &suffix) { return label + "." + suffix; };
    auto add = [&](const std::string &suffix, bool condition = true) {
      if (condition)
        table[key(suffix)].add(q, q.one, q.proposed);
    };
    add("issued");
    add(q.clear ? "clear" : "overlap");
    add(q.earlier ? "later_row" : "first_row");
    add(q.unknown ? "unknown" : "known");
    add(!d.x ? "start" : "inside");
    add(d.h == 0 ? "immediate" : (d.h < 3 ? "offset_1_2" : "offset_3_5"));
    add(d.w == 1 ? "one_word" : "longer_X");
    add(d.w == d.v ? "equal" : "different");
    add(d.h + d.w >= int(horizon) ? "no_tail" : "tail");
    add(one[i].n == 1 ? "one_site" : "several_sites");
    add(one[i].pages == 1 ? "one_article" : "several_articles");
    add(one[i].width == three[i].width ? "no_drop" : "drop");
    add("near", one[i].width == three[i].width + 1);
    add("literal_donor", q.one == q.donor());
    add("elsewhere_donor", q.one != q.donor());
    add("previously_written", q.one == q.proposed);

    auto compare = [&](const std::string &name, const Reply &alt) {
      table[key("vs_" + name)].add(q, alt, q.proposed);
    };
    compare("three", three[i].answer(q.training, false));
    compare("donor", q.donor());
    Result ballot{d, 0, 0, 1, q.proposed, q.one, {}};
    Alternatives control(q.training, q.row.first(q.cut), ballot);
    if (control.movable)
      compare("neighbor", control.adjacent);
    compare("shift", control.shifted);
    compare("first", control.first);
    Reply prepend{}, insert{};
    auto donor_reply = q.donor();
    for (Id k = 0; k < horizon; ++k) {
      prepend[k] = k < d.w ? q.x()[k] : donor_reply[k - d.w];
      insert[k] =
          k < d.h ? donor_reply[k]
                  : (k < Id(d.h) + d.w ? q.x()[k - d.h] : donor_reply[k - d.w]);
    }
    compare("prepend", prepend);
    compare("insert", insert);

    bool full_x = q.at(q.x(), d.h), full_y = q.at(q.y(), d.h);
    add("X_only", full_x && !full_y);
    add("Y_only", full_y && !full_x);
    add("neither", !full_x && !full_y);
    add("both", full_x && full_y);
    add("complete_X_visible", d.h + d.w <= int(horizon));
    add("new_output", !e.first);
    add("observed_output", e.first && e.first != missing);
    add("short_output", e.first == missing);
    add("short_truth", q.remaining() < horizon);
    add("new_truth", q.novel);
    add("observed_truth", !q.novel && q.remaining() >= horizon);
    add("clear_new_truth", q.novel && q.clear);
    add("clear_new_output", !e.first && q.clear);
    bool fair = q.remaining() >= Id(d.h) + std::max(d.w, d.v) + 1;
    add("room", fair);
    if (fair) {
      add("room_also_right", q.at(q.x(), d.h + 1));
      add("room_inside", d.h > 0);
      add("inside_also_right", d.h > 0 && q.at(q.x(), d.h + 1));
    }
    if (label != "all")
      flags(label, q, a);

    if (q.one == q.proposed)
      return;
    add("changed");
    auto &used = seen[label];
    Wide site = (Wide(row) << 32) | (q.cut + d.h);
    if (used.position.insert(site).second)
      add("first_at_site");
    if (used.page.insert(q.page).second)
      add("first_per_article");
    if (q.remaining() < horizon)
      return;
    auto &full = seen[key("six")];
    auto c = q.row.subspan(q.cut - 3, 3);
    Clusters::Key frame{
        d.x ? q.row[d.x - 1] : 0, q.row[d.x + d.w], c[0], c[1], c[2], d.h, d.w};
    for (Id z = 0; z < horizon; ++z)
      frame.push_back(z >= d.h && z < Id(d.h) + d.w ? missing : q.proposed[z]);
    if (full.pattern.insert(frame).second)
      add("first_per_frame");
    if (full.position.insert(site).second)
      add("first_six_at_site");
    if (full.page.insert(q.page).second)
      add("first_six_per_article");
    if (full.donor.insert(donor).second)
      add("first_per_donor");
    if (full.reply.insert(q.proposed).second)
      add("first_per_reply");
    clusters.add(key("article"), {q.page}, q);
    clusters.add(key("location"), {row, position + d.h}, q);
    clusters.add(key("frame"), frame, q);
    clusters.add(key("origin"), {c[0], c[1], c[2]}, q);
    clusters.add(key("source"), {donor}, q);
    clusters.add(key("spelling"), {q.y().begin(), q.y().end()}, q);
  }

  void run(Path path) {
    require(additions.size() == presence.size() &&
                issued.size() == prior.size() + additions.size(),
            "Mismatch among published decisions");
    Id i = 0, j = 0, last = missing;
    for (auto &w : issued.view()) {
      require(last == missing || last < w.number, "Repeated opening");
      last = w.number;
      if (i < prior.size() && prior[i].number == w.number) {
        require(prior[i++].proposal == w.proposal, "Overrode existing guard");
        continue;
      }
      auto &a = additions[j];
      auto &e = presence[j++];
      require(a.d.number == w.number && w.proposal == a.proposal &&
                  e.number == w.number && a.origin < number_origins,
              "Different outgoing reply");
      auto q = read(a.d);
      require(q.proposed == w.proposal, "Failed to reconstruct writer");
      if (e.first && e.first != missing)
        require(std::ranges::equal(w.proposal,
                                   q.training.subspan(e.first, horizon)),
                "False exposure");
      if (!e.first && w.proposal == q.truth)
        require(q.novel, "Incorrect novelty");
      Id article = source_pages[train.row_at(a.d.p)];
      describe("all", q, target.starts[row] + q.cut, article, e, a);
      describe(std::string(labels[a.origin]), q, target.starts[row] + q.cut,
               article, e, a);
    }
    require(i == prior.size() && j == additions.size(), "Missed a decision");
    row = 0;
    j = 0;
    for (auto &a : independent.view()) {
      auto q = read(a.d);
      require(q.proposed == a.proposal && a.origin == shorter_choice,
              "Independent mismatch");
      flags("independent", q, a);
      table["independent.issued"].add(q, q.one, q.proposed);
      table["independent.vs_donor"].add(q, q.donor(), q.proposed);
      while (j < additions.size() && additions[j].d.number < a.d.number)
        ++j;
      require(additions[j].d.number == a.d.number,
              "Missing overlapping choice");
      auto &b = additions[j];
      if (b.proposal != q.proposed)
        table["independent.disagreement"].add(q, b.proposal, q.proposed);
    }
    clusters.report(path);
    show();
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected base, split, output stem and clusters");
  Review({argv[1], argv[2]}, argv[3]).run(argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
