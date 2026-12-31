// The author, screens and selected alternatives enter only here.
#include "../../overlap/lookup.hpp"
#include "../gap/score.hpp"
#include "slot.hpp"
#include <iostream>
#include <map>

namespace {
using namespace slot;
using gap_scoring::Adjustments;
using gap_scoring::Panel;
using gap_scoring::Total;
using Key = std::array<std::string_view, 3>;
using Books = std::map<Key, Panel>;
constexpr std::array titles{"one", "strong", "combined"};

struct Results {
  bool whole;
  Adjustments stronger, published;
  File<Written> fixed, moved_file;
  Id at = 0, other_at = 0;
  std::array<Id, total> last{};
  std::array<Total, 3> totals{};
  Books panels;
  Results(Source s, const Path &folder, const Path &file, const Path &blank,
          bool w)
      : whole(w),
        stronger(blank.empty()
                     ? s.table("literal", w ? "strong_six" : "strong_next")
                     : blank),
        published(file), fixed(folder / "exact"), moved_file(folder / "other") {
    last.fill(missing);
  }
  void observe(Id i, Id article, const Frame *r, const Literal &direct,
               Reply truth, Span train, const File<uint8_t> &alphabet,
               bool clear, bool unseen, const joint::Lookup &db) {
    auto a = direct.answer(train, !whole);
    auto b = stronger.reuse(i, a);
    auto c = published.reuse(i, b);
    std::array controls{a, b, c};
    bool eligible = !whole || truth.back();
    auto same = [&](Reply a, Reply b) { return whole ? a == b : a[0] == b[0]; };
    auto hit = [&](Reply v) { return same(v, truth); };
    if (eligible)
      for (Id j = 0; j < controls.size(); ++j)
        totals[j].consider(hit(controls[j]));
    if (!r)
      return;
    auto raw = after(train, r->donor);
    require(raw[0] == r->z && r->d <= direct.width + 1,
            "Incompatible placement");
    for (Id j = 0; j < total; ++j) {
      auto &vote = r->methods[j];
      if (!vote.n)
        continue;
      bool first = last[j] != article;
      last[j] = article;
      Reply proposal = raw;
      proposal[0] = vote.f;
      bool primary = j == exact || j == other;
      if (primary) {
        auto &record = j == exact ? fixed[at++] : moved_file[other_at++];
        require(record.number == i && record.proposal == proposal,
                "Filed reply differs");
      }
      if (!eligible)
        continue;
      auto add = [&](std::string_view scope, std::string_view base, Reply old) {
        panels[{labels[j], scope, base}].add(article, hit(old), hit(proposal),
                                             !same(proposal, old));
      };
      add("issued", "donor", raw);
      if (!primary)
        continue;
      for (Id h = 0; h < controls.size(); ++h)
        add("issued", titles[h], controls[h]);
      auto compare = [&](std::string_view name) {
        add(name, "donor", raw);
        add(name, "combined", c);
      };
      Id distance = j == exact ? r->d : shift(r->d);
      Support proof = j == exact ? r->main : r->alternate;
      require(train[vote.xp] == r->x && train[vote.xp + distance] == vote.f &&
                  train[proof.yp] == r->y && train[proof.yp + distance] == r->z,
              "Inconsistent source words");
      if (first)
        compare("first");
      if (clear)
        compare("clear");
      if (vote.votes > 1)
        compare("repeated");
      if (proof.flags & 1)
        compare("pages");
      if (proof.flags & 2)
        compare("middles");
      if (!(proof.flags & 4))
        compare("new_distance");
      if (!(proof.flags & 8))
        compare("new_xqf");
      if (r->d > direct.width)
        compare("new_xq");
      if (unseen)
        compare("author_new_six");
      bool letters = alphabet[r->x] && alphabet[r->y] && alphabet[r->z] &&
                     alphabet[vote.f];
      if (letters)
        compare("letters");
      if (letters && alphabet[truth[0]])
        compare("letters_with_author");
      if (!whole) {
        for (Id h = 0; h < total; ++h) {
          if (h == j || !r->methods[h].n)
            continue;
          Reply baseline = raw;
          baseline[0] = r->methods[h].f;
          add("both", labels[h], baseline);
        }
        if (r->methods[allow].f == r->z)
          compare("allow_keeps_z");
        if (vote.votes >= 2 && vote.votes * 2 > vote.n)
          compare("majority");
      } else {
        Reply from_x = after(train, vote.xp + distance - 1);
        require(from_x[0] == vote.f, "Changed the first Mass");
        add("issued", "x_tail", from_x);
        if (proposal.back() && !db.contains(proposal)) {
          compare("proposed_new_six");
          if (unseen)
            compare("both_new_six");
        }
      }
    }
  }
  void show(std::ostream &out, std::ostream &all) {
    require(at == fixed.size() && other_at == moved_file.size(),
            "Unread proposals");
    stronger.done();
    published.done();
    for (auto &[key, p] : panels) {
      p.close();
      auto [focus, group, base] = key;
      require(p.before + p.gain == p.after + p.loss &&
                  p.gain + p.loss <= p.changed,
              "Paired counts disagree");
      out << (whole ? 6 : 1) << '\t' << focus << '\t' << group << '\t' << base
          << '\t' << p.n << '\t' << p.pages << '\t' << p.changed << '\t'
          << p.before << '\t' << p.after << '\t' << p.gain << '\t' << p.loss
          << '\t' << p.ahead << '\t' << p.behind << '\t' << p.high << '\t'
          << p.low << '\n';
    }
    for (auto name : {exact, other})
      for (Id h = 0; h < 3; ++h)
        panels[{labels[name], "issued", titles[h]}].show(
            all, whole, titles[h], labels[name], totals[h]);
  }
};

void run(Source s, const Path &folder, const Path &work, const Path &out,
         const Path &blank) {
  Text held(s.target());
  File<Id> text(s.index() / "text"), offsets(s.index() / "counts"),
      positions(s.index() / "positions"), pages(s.target() / "pages"),
      overlap(s.table("overlap", "rows")), present(s.table("overlap", "six"));
  File<uint8_t> letters(s.target() / "letters");
  File<Literal> one(s.table("literal", "one"));
  File<Frame> frames(folder / "observations");
  require(one.size() == held.tokens() && present.size() == one.size() &&
              pages.size() == held.rows() && overlap.size() == 2 * held.rows(),
          "Invalid table dimensions");
  joint::Lookup db(text.view(), offsets.view(), positions.view());
  Results next(s, folder, work / (s.split + ".next"), blank, false);
  Results six(s, folder, work / (s.split + ".six"), blank, true);
  Id at = 0;
  for (Id row = 0; row < held.rows(); ++row) {
    bool clear = !overlap[2 * row] && !overlap[2 * row + 1];
    auto line = held.row(row);
    for (Id k = 1; k <= line.size(); ++k) {
      Id pos = held.starts[row] + k - 1, i = pos - row - 2;
      auto r =
          at < frames.size() && frames[at].i == i ? &frames[at++] : nullptr;
      Reply truth = after(held.words.view(), pos);
      for (auto trial : {&next, &six})
        trial->observe(i, pages[row], r, one[i], truth, text.view(), letters,
                       clear, !present[i], db);
    }
  }
  require(at == frames.size(), "Unmatched requests");
  std::ofstream pairs(out / "pairs.tsv"), all(out / "all.tsv");
  pairs.exceptions(std::ios::badbit | std::ios::failbit);
  all.exceptions(std::ios::badbit | std::ios::failbit);
  pairs << "horizon\tmethod\tgroup\tbaseline\tn\tpages\tchanged\tbefore\tafter"
           "\tgain\tloss\tup\tdown\tlargest\tsmallest\n";
  Panel::header(all);
  next.show(pairs, all);
  six.show(pairs, all);
  pairs.close();
  all.close();
}
} // namespace

int main(int argc, char **argv) try {
  prose::require(argc == 6 || argc == 7,
                 "Expected base split slot_work study out [empty]");
  run({argv[1], argv[2]}, argv[3], argv[4], argv[5], argc == 7 ? argv[6] : "");
} catch (std::exception &err) {
  std::cerr << err.what() << '\n';
  return 1;
}
