// Compare the five follow-up ledgers with the original column reply.
// All control ballots use only visible rows and the full training panel.
#include "evaluate.hpp"
#include "origins.hpp"
#include "slot.hpp"
#include "unrelated.hpp"
#include <map>
#include <unordered_set>
using namespace history;

struct Exchange {
  std::string name;
  File<prose::Written> file;
  Id index = 0;
  Pair score;
  Id first = missing;
  std::array<Id, 3> examples{missing, missing, missing};
  Exchange(const Files &f, std::string label)
      : name(label), file(f.source(label)) {}
  bool has(Id n) const {
    return index < file.size() && file[index].number == n;
  }
};

struct Inventory {
  std::unordered_set<Id> words;
  void clear() { words.clear(); }
  void add(View v, Id first, Id stop, Id) {
    words.insert(v.begin() + first, v.begin() + stop);
  }
};

struct Probe {
  Exchange e_rest, j_rest, indirect, topic, phrase;
  std::array<Exchange *, 5> rows;
  std::map<std::string, Pair> scores;
  File<Slot> slots;
  File<Id> witnesses, counts;
  File<Counterpart> history;
  size_t s = 0, offset = 0;
  Id start = 0;
  View train;
  Marks letters;
  std::vector<Id> previous, last;
  Unrelated foreign;
  Inventory other;
  Vote voter;
  std::ofstream examples;
  Probe(const Files &f, View original, Marks flags)
      : e_rest(f, "E-rest"), j_rest(f, "J-rest"), indirect(f, "E-rare"),
        topic(f, "E-top"), phrase(f, "J-phrase"),
        rows{&e_rest, &j_rest, &indirect, &topic, &phrase},
        slots(f.source("slots")),
        witnesses(f.table("literal", "one.witnesses")),
        counts(f.index() / "counts"), history(f.source("sources")),
        train(original), letters(flags), previous(flags.size()),
        last(flags.size()), foreign(f, original),
        examples(f.path("probe-examples.tsv")) {
    examples.exceptions(std::ios::badbit | std::ios::failbit);
    examples << "method\teffect\tnumber\n";
  }
  Id frequency(Id x) const { return counts[x + 1] - counts[x]; }
  bool rare(Id x) const { return letters[x] && frequency(x) < 4096; }
  // The same Mass may occur both before the current paragraph and in it.
  bool earlier(Id x, Id begin) const {
    Id p = last[x] < begin ? last[x] : previous[x];
    return p >= start && p < begin;
  }
  void clue(View sites, Id begin, Id row, const Reply &t, const Result &picked,
            const Target &target) {
    foreign.start(history[row], other);
    auto &answer = picked.answer;
    Id k = 1;
    while (k < horizon && !(rare(answer[k]) && earlier(answer[k], begin)))
      ++k;
    require(k < horizon && letters[answer[0]] && last[answer[0]] < start,
            "Expected an indirect article witness");
    std::unordered_map<Id, Id> support;
    for (auto p : sites)
      ++support[train[p + 1]];
    require(support[answer[0]] == t.first_votes, "Lost the strongest vote");
    Match any, unseen, other_page, here, same_position, same_band;
    auto band = [&](Id x) { return std::bit_width(frequency(x)); };
    for (auto p : sites) {
      auto text = read(train, p);
      Id y = text[0];
      if (support[y] != t.first_votes)
        continue;
      bool uncommon = false, linked = false, within = false, elsewhere = false;
      for (Id w : text)
        if (rare(w)) {
          uncommon = true;
          linked |= earlier(w, begin);
          within |= last[w] >= begin;
          elsewhere |= other.words.contains(w);
        }
      if (elsewhere)
        other_page.add(t.width, {p, 0});
      if (within)
        here.add(t.width, {p, 0});
      if (!uncommon)
        continue;
      any.add(t.width, {p, 0});
      if (!letters[y] || last[y] >= start || y == answer[0])
        continue;
      unseen.add(t.width, {p, 0});
      if (linked || !rare(text[k]))
        continue;
      same_position.add(t.width, {p, 0});
      if (band(y) == band(answer[0]) && band(text[k]) == band(answer[k]))
        same_band.add(t.width, {p, 0});
    }
    auto compare = [&](std::string name, const Match &m) {
      if (m.sites.empty())
        return;
      auto r = voter.tally(train, m, {});
      Result competitor(r.answer(train, true), target);
      scores["E-rare.over-" + name].add(target, competitor, picked);
    };
    compare("any", any);
    compare("new-first", unseen);
    compare("U", other_page);
    compare("P", here);
    compare("position", same_position);
    compare("band", same_band);
  }

  void placement(const Slot &slot, View sites, const Reply &t, View visible,
                 Id begin, const Target &target, const Result &old,
                 const Result &after, const std::string &label) {
    require(slot.donor && slot.occurrences >= 2 &&
                slot.put(old.answer, visible, slot.donor) == after.answer,
            "Missing repeated donor");
    auto compare = [&](std::string group, Id p) {
      Result before(slot.put(old.answer, visible, p), target);
      scores[label + ".over-" + group].add(target, before, after);
    };
    compare("left", slot.left_only);
    compare("right", slot.right_only);
    bool observed = false, complete = false, varied = false;
    Id k = slot.position, new_mass = after.answer[k], votes = 0;
    for (auto p : sites) {
      auto reply = read(train, p);
      observed |= reply[k] == new_mass;
      complete |= reply == after.answer;
      votes += reply[0] == after.answer[0];
      bool changes = letters[reply[k]] && reply[k] != old.answer[k];
      reply[k] = old.answer[k];
      varied |= changes && reply == old.answer;
    }
    require(varied, "No evidence for another word in this position");
    auto record = [&](std::string group) {
      scores[label + "." + group].add(target, old, after);
    };
    record(observed ? "known-position" : "new-position");
    record(complete ? "known-answer" : "new-answer");
    record(votes == t.first_votes ? "top" : "fewer");
    record(slot.left > k ? "visible" : "internal");
    record(slot.donor < begin ? "earlier" : "within");
    record(slot.votes >= 2 ? "several" : "single");
    record("position" + std::to_string(k + 1));
    if (new_mass >= counts.size() - 1)
      record("unknown");
    if (earlier(new_mass, begin) && last[new_mass] >= begin)
      record("both");
    if (std::all_of(after.answer.begin(), after.answer.end(),
                    [&](Id x) { return letters[x]; }))
      record("alpha");
    if (target.six() && after.equal == horizon && complete)
      require(target.training, "Matched training row incorrectly called new");
  }

  void visit(Id n, Id p, Exposure e, const Target &target,
             const Alternatives &a, const Input &in) {
    Id begin = p + 1 - e.visible, row = p - n - 2;
    if (e.initial && e.visible == 1)
      start = begin;
    Id x = in.text[p];
    if (last[x] < begin)
      previous[x] = last[x];
    last[x] = p;
    auto t = a.one.reply;
    auto sites = witnesses.view().subspan(offset, t.count());
    offset += t.count();
    Result old(a.one.column, target);
    std::array<Slot, 3> donors{};
    while (s < slots.size() && slots[s].number == n) {
      auto &q = slots[s++];
      if (q.source <= Joint)
        donors[q.source] = q;
    }
    for (auto *r : rows) {
      if (!r->has(n)) {
        r->score.add(target, old, old, false);
        continue;
      }
      Result after(r->file[r->index++].proposal, target);
      require(t.count() >= 2 && old.answer != after.answer,
              "Invalid follow-up ledger");
      r->score.add(target, old, after);
      auto record = [&](std::string group) {
        scores[r->name + "." + group].add(target, old, after);
      };
      record("active");
      if (e.clear && e.separate)
        record("separate");
      if (target.six() && r->first != target.page) {
        record("first");
        r->first = target.page;
      }
      if (r == &e_rest || r == &j_rest) {
        placement(donors[r == &e_rest ? Earlier : Joint], sites, t,
                  in.text.first(p + 1), begin, target, old, after, r->name);
      } else if (r == &indirect) {
        clue(sites, begin, row, t, after, target);
      }
      if (e.clear && e.separate && target.six() &&
          (old.equal == horizon || after.equal == horizon)) {
        Id effect = old.equal == horizon ? 0 : target.novel() ? 2 : 1;
        if (r->examples[effect] != target.page) {
          r->examples[effect] = target.page;
          examples << r->name << '\t' << effect << '\t' << n << '\n';
        }
      }
    }
  }
  void save(const Files &f) {
    require(offset == witnesses.size() && s == slots.size(),
            "Unexpected number of positions");
    examples.close();
    std::ofstream out(f.path("probe.tsv"));
    out.exceptions(std::ios::badbit | std::ios::failbit);
    out << std::fixed << std::setprecision(8);
    Pair::header(out);
    for (auto *r : rows) {
      require(r->index == r->file.size(), "Unread exchange entries");
      r->score.print(out, r->name);
    }
    for (auto &[name, pair] : scores)
      pair.print(out, name);
    out.close();
  }
};

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  Evaluation input(f);
  Probe study(f, input.original.view(), input.in.letters);
  input.visit([&](Id n, Id p, Exposure e, const Target &t,
                  const Alternatives &a,
                  const Local &) { study.visit(n, p, e, t, a, input.in); });
  study.save(f);
}
