// Three comparisons using link positions only after issuing the replies.
#pragma once
#include "labels.hpp"

namespace references {
struct EarlierCount {
  Id n = 0, labeled = 0, actual = 0, linked = 0, same = 0, alias = 0;
  Id left = 0, right = 0, left_match = 0, right_match = 0, twice = 0;
  void add(bool full, bool equal, Id key, Link a, Link b, Link c) {
    ++n;
    labeled += key > 0;
    actual += full;
    linked += bool(b);
    twice += equal;
    if (!key)
      return;
    same += b.key == key;
    alias += b.key == key && !equal;
    left += bool(a);
    right += bool(c);
    left_match += a.key == key;
    right_match += c.key == key;
  }
  void write(std::ostream &out) {
    for (auto v : {n, labeled, actual, linked, twice, same, alias, left,
                   left_match, right, right_match})
      out << '\t' << v;
  }
};

struct Positions {
  Pairs pairs;
  Id labeled = 0, mass = 0, both = 0, left = 0, right = 0, literal = 0;
  Id control_links = 0;
  void add(Id page, Id key, bool same, Link a, Link b, Link prev, Link next,
           Link fixed) {
    labeled += bool(a);
    control_links += bool(b);
    mass += same;
    both += same && a.key == key;
    left += prev.key == key;
    right += next.key == key;
    literal += fixed.key == key;
    pairs.add(page, a.key == key, b.key == key);
  }
  void write(std::ostream &out) {
    pairs.write(out);
    for (auto v : {labeled, control_links, mass, both, pairs.own - both, left,
                   right, literal})
      out << '\t' << v;
  }
};

struct EqualMass {
  Id n = 0, same = 0;
  Pairs first, majority;
  void add(Id page, bool linked, const Display::Outside &x) {
    ++n;
    same += linked;
    if (x.pages)
      first.add(page, linked, x.first);
    if (x.has_majority)
      majority.add(page, linked, x.majority);
  }
  void write(std::ostream &out) {
    out << '\t' << n << '\t' << same;
    first.write(out);
    majority.write(out);
  }
};

struct Match {
  Id display, source_page, page, row, mask;
  Link author, donor;
  bool before, six, clear, exact;
};
struct Questions {
  Displays<Id> names;
  std::vector<Display> uses;
  std::vector<Match> outcomes;
  std::vector<bool> wanted;
  std::map<std::string, EqualMass> counts;
  std::map<std::string, First> first;

  explicit Questions(Id vocabulary) : wanted(vocabulary) {}
  void add(const Query &q, Span x, Link author, Link donor, bool before,
           bool six, bool exact) {
    auto [it, fresh] = names.try_emplace(x, names.size());
    if (fresh) {
      uses.emplace_back();
      wanted[x.front()] = true;
    }
    Id display = it->second;
    uses[display].exclude.try_emplace(q.source_page, 0);
    outcomes.push_back({display, q.source_page, q.page, q.row, q.mask, author,
                        donor, before, six, q.clear, exact});
  }
  template <class Observe>
  void collect(const Labels &train, const File<Id> &pages, Observe observe) {
    auto text = train.text.words.view();
    for (Id r = 0; r < train.text.rows(); ++r)
      train.each(r, [&](Link a) {
        observe(a.display(text), a.key, pages[r]);
        if (!wanted[text[a.start]])
          return;
        auto i = names.find(a.display(text));
        if (i != names.end())
          uses[i->second].add(pages[r], a.key);
      });
    for (auto &d : uses)
      d.finish();
  }
  void score() {
    for (auto &m : outcomes) {
      auto x = uses[m.display].outside(m.source_page, m.author.key);
      groups(m.mask, [&](const std::string &set) {
        auto report = [&](const std::string &region) {
          std::string prefix = set + "." + region + ".";
          bool initial = first[prefix].take(m.row, m.author.start);
          auto record = [&](const std::string &name, bool use) {
            if (use)
              counts[prefix + name].add(m.page, m.author.key == m.donor.key, x);
          };
          record("all", true);
          record("varied", x.varied);
          record("first", initial);
          record("varied_first", initial && x.varied);
          record("varied_clear", m.clear && x.varied);
          record("varied_confirmed", m.exact && x.varied);
        };
        if (m.before)
          report("D");
        else {
          if (m.six)
            report("E6");
          report("E24");
        }
        if (m.six)
          report("six");
        report("all24");
      });
    }
  }
};

struct Observations {
  std::map<std::string, EarlierCount> earlier;
  std::map<std::string, Positions> moves;
  std::map<std::string, First> used;
  Questions same;
  const Titles &titles;
  Span prompt, train;

  Observations(Id n, const Titles &names, Span recipient, Span source)
      : same(n), titles(names), prompt(recipient), train(source) {}

  void origin(const Query &q, const Links &line, const EarlierLinks &past,
              Id start, Id end) {
    auto d = q.d;
    auto x = prompt.subspan(start + d.x, d.w);
    auto name = at(line, start + d.x);
    bool direct = name.width() == d.w;
    if (!direct)
      name = past.previous(start + d.x, x);
    Id p = q.cut() + d.h;
    bool full = p + d.w <= end && std::ranges::equal(x, prompt.subspan(p, d.w));
    auto answer = at(line, p);
    auto left = d.h ? at(line, p - 1) : Link{};
    auto right = at(line, p + 1);
    bool equal = full && answer.width() == d.w;
    groups(q.mask, [&](const std::string &group) {
      auto count = [&](const std::string &label) {
        earlier[group + "." + label].add(full, equal, name.key, left, answer,
                                         right);
      };
      count("all");
      if (!name)
        return;
      count(direct ? "direct" : "elsewhere");
      if (d.h && p + 1 < end)
        count(direct ? "direct_inside" : "elsewhere_inside");
    });
  }

  void compare(const Query &q, Link a, const Links &donor, const Links &one,
               bool before, bool six) {
    auto d = q.d;
    int64_t offset = a.start - q.cut();
    int64_t base = d.p + 1 + offset;
    int64_t shifted = base + d.v - d.w;
    auto pos = before ? base : shifted;
    auto aligned = at(donor, pos);
    auto control = at(donor, before ? shifted : base);
    auto left = at(donor, pos - 1);
    auto right = at(donor, pos + 1);
    auto literal = at(one, q.literal + 1 + offset);
    auto mass = a.display(prompt);
    bool equal = aligned && std::ranges::equal(mass, aligned.display(train));
    bool different =
        !equal &&
        (!control || !std::ranges::equal(mass, control.display(train)));
    bool room = std::min(base, shifted) >= q.source_first &&
                std::max(base, shifted) + a.width() <= q.source_end;
    bool exact = titles.exact(a.key);
    if (equal)
      same.add(q, mass, a, aligned, before, six, exact);
    groups(q.mask, [&](const std::string &set) {
      auto report = [&](const std::string &band) {
        std::string key = set + "." + band + ".";
        auto count = [&](const std::string &label) {
          moves[key + label].add(q.page, a.key, equal, aligned, control, left,
                                 right, literal);
        };
        count("all");
        if (d.w == d.v) {
          count("equal");
          return;
        }
        count("unequal");
        count(d.w > d.v ? "wider" : "narrower");
        if (room)
          count("unequal_room");
        if (aligned && control)
          count("unequal_both_linked");
        if (different) {
          count("unequal_different");
          if (aligned && control)
            count("unequal_different_linked");
        }
        if (q.clear)
          count("unequal_clear");
        if (used[key].take(q.row, a.start))
          count("unequal_first");
        if (exact)
          count("unequal_confirmed");
      };
      if (before)
        report("D");
      else {
        if (six)
          report("E6");
        report("E24");
      }
    });
  }

  void consider(const Query &q, const Links &line, const Links &donor,
                const Links &one) {
    for (auto a : line) {
      if (a.start < q.cut() || a.end > q.cut() + 24)
        continue;
      bool before = a.end <= q.cut() + q.d.h;
      if (!before && a.start < q.cut() + q.d.h + q.d.w)
        continue;
      compare(q, a, donor, one, before, a.end <= q.cut() + horizon);
    }
  }

  template <class T>
  static void write(std::map<std::string, T> &table, const std::string &file,
                    const char *columns) {
    std::ofstream out(file);
    out.exceptions(std::ios::badbit | std::ios::failbit);
    out << "group\t" << columns << '\n';
    for (auto &[key, v] : table) {
      out << key;
      v.write(out);
      out << '\n';
    }
    out.close();
  }
  void save(const std::string &prefix) {
    write(earlier, prefix + ".aliases.tsv",
          "n\tlabeled\tX\tlinked\tlinked_X\tsame\talias\tleft\tleft_same"
          "\tright\tright_same");
    write(moves, prefix + ".positions.tsv",
          "n\tmatch\tcontrol\tgain\tloss\tup\tdown\tlinked\tcontrol_linked"
          "\tmass\tboth\tother_mass\tleft\tright\tliteral");
    write(same.counts, prefix + ".references.tsv",
          "n\tmatch\tother_n\taligned\tfirst\tgain\tloss\tup\tdown"
          "\tmajority_n\taligned_majority\tmajority\tmajority_gain"
          "\tmajority_loss\tmajority_up\tmajority_down");
  }
};
} // namespace references
