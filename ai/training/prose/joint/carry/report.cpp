// Score filed continuations at later positions. Earlier generated words can
// already have departed from the author before the new decision begins.
#include "../gap/score.hpp"
#include "read.hpp"
#include <iostream>
#include <map>

namespace {
using namespace carry;
using gap_scoring::Name;
using gap_scoring::Panel;

constexpr std::array<std::pair<Kind, Kind>, 16> contrasts{{
    {free_last, designated},
    {unlinked, designated},
    {strict, designated},
    {incidental, designated},
    {incidental, strict},
    {other, designated},
    {exact, designated},
    {donor, designated},
    {donor_replace, designated},
    {donor, donor_replace},
    {designated, after_vote},
    {designated, always},
    {designated, supported},
    {always, supported},
    {after_vote, supported},
    {donor_replace, supported},
}};
constexpr std::array marked{always, supported, after_vote, donor_replace};
struct Coverage {
  Id total = 0, articles = 0, previous = missing, available = 0, correct = 0;
  Id six = 0, twelve = 0, real = 0;
  std::array<Id, kinds> votes{};
  void add(const Record &r, Id page, bool ok, bool same, Id left) {
    ++total;
    articles += page != previous;
    previous = page;
    available += ok;
    correct += same;
    real += left > 0;
    six += left >= 6;
    twelve += left >= 12;
    for (Id k = 0; k < kinds; ++k)
      votes[k] += r.vote[k].n != 0;
  }
};
struct Event {
  Id n = 0, valid = 0, real = 0, x = 0, y = 0, neighbors = 0;
  Id left = 0, middle = 0, right = 0, correct = 0, same_x = 0, same_y = 0;
  void add(Span words, Id at, Id remaining, const carry::Reply &v, Id mass,
           Id j, bool prefix) {
    ++n;
    if (j > remaining)
      return;
    ++valid;
    if (j == remaining)
      return;
    ++real;
    Id p = at + j;
    x += words[p] == mass;
    y += words[p] == v.y;
    if (j + 1 < remaining) {
      ++neighbors;
      left += words[p - 1] == mass;
      middle += words[p] == mass;
      right += words[p + 1] == mass;
    }
    if (prefix &&
        std::equal(v.words.begin(), v.words.begin() + j, words.begin() + at)) {
      ++correct;
      same_x += words[p] == mass;
      same_y += words[p] == v.y;
    }
  }
};
struct Tables {
  std::map<Name, Coverage> coverage;
  std::map<std::tuple<Name, Kind, Kind, Name>, Panel> effects;
  std::map<std::tuple<Name, Kind, Name>, Event> events;
  void observe(const Record &r, Id article, Span words, Id at, Id remaining,
               bool valid, bool same, const std::vector<Name> &groups) {
    Tail gold{};
    if (valid)
      std::copy_n(words.begin() + at, std::min(remaining, depth), gold.begin());
    for (Name group : groups) {
      coverage[group].add(r, article, valid, same, remaining);
      if (!valid)
        continue;
      for (auto [from, to] : contrasts) {
        auto &a = r.vote[from], &b = r.vote[to];
        if (!a.n || !b.n)
          continue;
        auto pair = [&](Name label, Id length) {
          auto eq = [length](const Tail &v, const Tail &w) {
            return std::equal(v.begin(), v.begin() + length, w.begin());
          };
          effects[{group, from, to, label}].add(article, eq(a.words, gold),
                                                eq(b.words, gold),
                                                !eq(a.words, b.words));
        };
        pair("one", 1);
        if (remaining >= 6)
          pair("six", 6);
        if (remaining >= depth)
          pair("twelve", depth);
        pair("through_end", depth);
        if (r.extra < horizon)
          pair("rest", horizon - r.extra);
      }
      for (auto method : marked) {
        auto &v = r.vote[method];
        if (!v.marks)
          continue;
        Id j = std::countr_zero(v.marks);
        require(j < depth && v.words[j] == r.x && v.y != r.x,
                "Unexpected mark");
        auto count = [&](Name scope) {
          events[{group, method, scope}].add(words, at, remaining, v, r.x, j,
                                             same);
        };
        count("all");
        count(r.extra + j < horizon ? "within" : "beyond");
      }
    }
  }
  void report(const Path &dest) {
    std::ofstream a(dest / "coverage.tsv"), b(dest / "pairs.tsv"),
        c(dest / "events.tsv");
    for (auto *f : {&a, &b, &c})
      f->exceptions(std::ios::badbit | std::ios::failbit);
    a << "group\tn\tpages\tavailable\tprior_right\treal\tsix\ttwelve";
    for (Name name : labels)
      a << '\t' << name;
    a << '\n';
    for (auto &[group, v] : coverage) {
      a << group << '\t' << v.total << '\t' << v.articles << '\t' << v.available
        << '\t' << v.correct << '\t' << v.real << '\t' << v.six << '\t'
        << v.twelve;
      for (Id x : v.votes)
        a << '\t' << x;
      a << '\n';
    }
    b << "group\tbase\tmethod\thorizon\tn\tpages\tchanged\tbefore\tafter"
         "\tgain\tloss\tup\tdown\tmax\tmin\n";
    for (auto &[key, p] : effects) {
      auto [group, from, to, h] = key;
      p.close();
      require(p.before + p.gain == p.after + p.loss &&
                  p.changed >= p.gain + p.loss && p.n >= p.changed &&
                  p.pages >= p.ahead + p.behind,
              "Paired decisions differ");
      b << group << '\t' << labels[from] << '\t' << labels[to] << '\t' << h
        << '\t' << p.n << '\t' << p.pages << '\t' << p.changed << '\t'
        << p.before << '\t' << p.after << '\t' << p.gain << '\t' << p.loss
        << '\t' << p.ahead << '\t' << p.behind << '\t' << p.high << '\t'
        << p.low << '\n';
    }
    c << "group\tmethod\tposition\tn\tavailable\treal\tx\ty\tneighbors"
         "\tleft\tmiddle\tright\tprior_right\tprior_x\tprior_y\n";
    for (auto &[key, p] : events) {
      auto [group, method, area] = key;
      require(p.real >= p.x + p.y && p.correct >= p.same_x + p.same_y &&
                  p.n >= p.valid && p.valid >= p.real && p.neighbors <= p.real,
              "Impossible mark counts");
      c << group << '\t' << labels[method] << '\t' << area << '\t' << p.n
        << '\t' << p.valid << '\t' << p.real << '\t' << p.x << '\t' << p.y
        << '\t' << p.neighbors << '\t' << p.left << '\t' << p.middle << '\t'
        << p.right << '\t' << p.correct << '\t' << p.same_x << '\t' << p.same_y
        << '\n';
    }
    a.close();
    b.close();
    c.close();
  }
};

void run(Source s, const Path &ex, const Path &rows, const Path &out) {
  Text target(s.target());
  File<Id> train(s.index() / "text"), pages(s.target() / "pages"),
      screen(s.table("overlap", "rows"));
  File<uint8_t> letters(s.target() / "letters");
  File<placement::Record> initial(ex);
  File<Record> replies(rows);
  Id cursor = 0, row = 0, page = missing;
  Tables results;
  for (auto &a : initial.view()) {
    if (!a.accepted())
      continue;
    auto &r = replies[cursor++];
    Id i = a.number;
    require(i == r.i && r.x == a.x && r.extra == 1u + std::countr_zero(a.mask),
            "First return differs");
    while (target.starts[row + 1] - (row + 1) - 2 <= i)
      ++row;
    Id p = i + row + 3, left = target.starts[row + 1] - p - 1;
    bool valid = r.extra <= left;
    auto original = a.transferred(train.view());
    bool same =
        valid && std::equal(original.begin(), original.begin() + r.extra,
                            target.words.view().begin() + p);
    std::vector<Name> groups{"all"};
    auto add = [&](Name key, bool ok) {
      if (ok)
        groups.push_back(key);
    };
    add("first", page != pages[row]);
    page = pages[row];
    add("clear", !screen[2 * row] && !screen[2 * row + 1]);
    add("alphabetic", letters[r.x]);
    groups.push_back(a.frequency ? "known" : "unknown");
    groups.push_back(r.fixed_x ? "fixed_x" : "no_fixed_x");
    groups.push_back(r.fixed_y ? "fixed_y" : "no_fixed_y");
    add("both_kinds", r.vote[strict].n && r.vote[incidental].n);
    add("multiple", r.vote[designated].n > 1);
    add("one_site", r.vote[designated].n == 1);
    add("unlinked", r.vote[unlinked].n);
    add("full_confirmation", a.exact.varied());
    add("correct_prompt", same);
    add("changed_prompt", valid && !same);
    results.observe(r, page, target.words.view(), p + r.extra,
                    valid ? left - r.extra : 0, valid, same, groups);
  }
  require(cursor == replies.size(), "Unused initial observations");
  results.report(out);
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 6, "Expected base split whole rows output");
  run({argv[1], argv[2]}, argv[3], argv[4], argv[5]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
