// Only here compare recorded sites with later words. Additional literal
// and earlier combined ballots can supply unchanged comparison answers.
#include "../gap/score.hpp"
#include "search.hpp"
#include <iostream>
#include <map>

namespace {
using namespace spacing;
using gap_scoring::Name;
using gap_scoring::Panel;

struct Ledger {
  File<Written> rows;
  Id at = 0;
  explicit Ledger(const Path &p) : rows(p) {}
  Reply lookup(Id i, Reply fallback) {
    while (at < rows.size() && rows[at].number < i)
      ++at;
    return at < rows.size() && rows[at].number == i ? rows[at].proposal
                                                    : fallback;
  }
};

struct Question {
  Id page, cut, left;
  Span prompt;
  bool clear;
  Reply gold;
  const File<Literal> &one;
  const File<uint8_t> &letters;
};

bool alpha(Span text, const Question &z, Id p, Kind direction) {
  Id q = 0, n = z.prompt.size();
  while (q < n && text[p - q] == z.prompt[n - 1 - q])
    ++q;
  bool extra = direction == prompt_longer;
  require(q && q + Id(extra) < n && text[p - q], "Missing interior position");
  Id middle = extra ? z.prompt[n - 1 - q] : text[p - q];
  return z.letters[middle] && z.letters[z.prompt[n - q]] &&
         z.letters[z.prompt[n - 1 - q - Id(extra)]];
}

struct Score {
  bool whole;
  Span text;
  Ledger literal, joint;
  Id prior = missing;
  std::map<std::array<Name, 4>, Panel> panels;

  Score(bool w, Source s, const Path &work, bool pilot, Span train)
      : whole(w), text(train),
        literal(pilot ? work / "empty"
                      : s.table("literal", w ? "strong_six" : "strong_next")),
        joint(work / (s.split + (w ? ".six" : ".next"))) {}

  void observe(const Record &r, const Question &z) {
    Id i = r.number;
    auto &one = z.one[i];
    auto simple = one.answer(text, !whole);
    auto strong = literal.lookup(i, simple);
    auto chosen = joint.lookup(i, strong);
    auto same = [&](const Reply &a, const Reply &b) {
      return whole ? a == b : a[0] == b[0];
    };
    std::array<Reply, kinds> unfiltered{}, strict{};
    std::array<Id, kinds> support{};
    std::array<bool, kinds> passes{};
    for (Id k = 0; k < kinds; ++k) {
      auto &a = r.choices[k];
      support[k] = whole ? a.whole : a.column;
      unfiltered[k] = a.n ? after(text, support[k]) : simple;
      passes[k] = approve(r, one, Kind(k), whole);
      strict[k] = passes[k] ? unfiltered[k] : strong;
    }
    bool changed = !same(strict[replace], strict[pooled]);
    bool first = changed && prior != z.page;
    if (first)
      prior = z.page;
    if (whole && z.left < horizon)
      return;

    auto count = [&](Name vote, Name scope, Name before, Name method, Reply old,
                     Reply now) {
      panels[{vote, scope, before, method}].add(
          z.page, same(old, z.gold), same(now, z.gold), !same(old, now));
    };
    Id k = whole ? horizon : 1;
    auto primary = [&](Name group) {
      count("strict", group, "replace", "pooled", strict[replace],
            strict[pooled]);
    };
    primary("all");
    if (changed)
      primary("changed");
    if (first)
      primary("first");
    if (z.clear)
      primary("clear");
    if (whole && z.cut % horizon == 1)
      primary("spaced");
    if (std::ranges::all_of(Span(z.gold).first(k),
                            [&](Id x) { return z.letters[x]; }))
      primary("author_letters");
    if (z.left >= k && one.width && z.one[i + k].width < one.width + k)
      primary("author_new_join");
    if (z.left == 0)
      primary("immediate_end");
    if (passes[replace] || passes[pooled])
      primary(!passes[replace]  ? "pooled_only"
              : !passes[pooled] ? "replace_only"
                                : "both_act");

    for (Id j = 0; j < kinds; ++j) {
      auto name = labels[j];
      count("strict", "all", "strong", name, strong, strict[j]);
      count("raw", "all", "one", name, simple, unfiltered[j]);
      if (r.choices[j].n)
        count("raw", "issued", "one", name, simple, unfiltered[j]);
      if (passes[j])
        count("strict", "issued", "strong", name, strong, strict[j]);
    }
    for (auto j : {replace, pooled}) {
      count("strict", "all", "joint", labels[j], chosen, strict[j]);
      if (passes[j])
        count("strict", "issued", "joint", labels[j], chosen, strict[j]);
    }
    count("raw", "all", "replace", "pooled", unfiltered[replace],
          unfiltered[pooled]);

    if (!r.choices[shift].n)
      return;
    Id a = r.choices[replace].depth(), b = r.choices[shift].depth();
    require(b >= r.minimum && b > one.width && (!changed || b >= a),
            "Change without a new site");
    primary(!a       ? "shift_alone"
            : b > a  ? "shift_longer"
            : b == a ? "tie"
                     : "replace_longer");
    for (auto d : {prompt_longer, source_longer, shift}) {
      Id new_k = r.choices[d].depth();
      if (!new_k || !a)
        continue;
      for (Name group : {"both", new_k < a   ? "replace_longer"
                                 : new_k > a ? "shift_longer"
                                             : "tie"})
        count("raw", group, "replace", labels[d], unfiltered[replace],
              unfiltered[d]);
    }
    if (r.choices[prompt_longer].n && r.choices[source_longer].n)
      count("raw", "both", "prompt", "source", unfiltered[prompt_longer],
            unfiltered[source_longer]);
    Id left = r.choices[prompt_longer].depth();
    Id right = r.choices[source_longer].depth();
    if (b > a && left != right) {
      Kind unique = left > right ? prompt_longer : source_longer;
      bool letters = alpha(text, z, support[unique], unique);
      primary(unique == prompt_longer ? "prompt_max" : "source_max");
      primary(letters ? "max_letters" : "max_other");
      if (letters)
        primary(unique == prompt_longer ? "prompt_letters" : "source_letters");
    }
  }

  void write(std::ostream &out) {
    for (auto &[key, p] : panels) {
      p.close();
      require(p.before + p.gain == p.after + p.loss &&
                  p.changed >= p.gain + p.loss && p.n >= p.changed &&
                  p.pages >= p.ahead + p.behind,
              "Impossible count");
      out << (whole ? 6 : 1);
      for (auto s : key)
        out << '\t' << s;
      out << '\t' << p.n << '\t' << p.pages << '\t' << p.changed << '\t'
          << p.before << '\t' << p.after << '\t' << p.gain << '\t' << p.loss
          << '\t' << p.ahead << '\t' << p.behind << '\t' << p.high << '\t'
          << p.low << '\n';
    }
  }
};

void run(Source s, bool pilot, const Path &work, const Path &dir,
         const Path &out) {
  Text target(s.target());
  File<Id> text(s.index() / "text"), pages(s.target() / "pages"),
      screen(s.table("overlap", "rows"));
  File<uint8_t> letters(s.target() / "letters");
  File<Literal> one(s.table("literal", "one"));
  File<Record> rows(dir / "rows");
  File<gap::Site> sites(dir / "sites");
  Score first(false, s, work, pilot, text.view());
  Score full(true, s, work, pilot, text.view());
  Id at = 0, position = 0;
  std::array<uint64_t, kinds> amounts{};
  uint64_t visited = 0, searches = 0;
  Id articles = 0, previous = missing;
  for (Id r = 0; r < target.rows(); ++r) {
    Id page = pages[r];
    if (!pilot && !sample(page))
      continue;
    articles += page != previous;
    previous = page;
    auto line = target.row(r);
    bool clear = !screen[2 * r] && !screen[2 * r + 1];
    for (Id cut = 1; cut <= line.size(); ++cut) {
      Id p = target.starts[r] + cut - 1, i = p - r - 2;
      auto &v = rows[at++];
      searches += v.minimum != 0;
      visited += v.visits;
      require(v.number == i && v.visits <= gap::capacity &&
                  (!v.minimum || v.minimum > one[i].width),
              "Wrong request");
      Id used = 0;
      for (Id j = 0; j < kinds; ++j) {
        auto &a = v.choices[j];
        amounts[j] += a.n != 0;
        if (j >= shift || !a.n)
          continue;
        auto block = sites.view().subspan(position, a.n);
        auto present = [&](Id x) {
          return std::ranges::binary_search(block, x, {}, &gap::Site::p);
        };
        require(present(a.whole) && present(a.column) && a.depth() >= v.minimum,
                "Missing contributing position");
        position += a.n;
        used += a.n;
      }
      require(used == v.observations, "Wrong site count");
      Question q{page,
                 cut,
                 Id(line.size() - cut),
                 line.first(cut),
                 clear,
                 after(target.words.view(), p),
                 one,
                 letters};
      first.observe(v, q);
      full.observe(v, q);
    }
  }
  require(at == rows.size() && position == sites.size(), "Unused decisions");
  std::ofstream pairs(out / "pairs.tsv"), coverage(out / "coverage.tsv");
  for (auto *f : {&pairs, &coverage})
    f->exceptions(std::ios::badbit | std::ios::failbit);
  pairs << "horizon\tvote\tgroup\tbase\tmethod\tn\tpages\tchanged\tbefore"
           "\tafter\tgain\tloss\tup\tdown\tlargest\tsmallest\n";
  first.write(pairs);
  full.write(pairs);
  coverage << "n\tpages\tsearched\tvisits\tsites";
  for (Name s : labels)
    coverage << '\t' << s;
  coverage << '\n'
           << at << '\t' << articles << '\t' << searches << '\t' << visited
           << '\t' << position;
  for (auto n : amounts)
    coverage << '\t' << n;
  coverage << '\n';
  coverage.close();
  pairs.close();
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 7, "Expected base split pilot work directory output");
  run({argv[1], argv[2]}, bool(std::stoul(argv[3])), argv[4], argv[5], argv[6]);
} catch (std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
