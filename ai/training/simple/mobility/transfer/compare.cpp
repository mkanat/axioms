// Replay only the changes in the two new sets of decisions.
#include "refine.hpp"
#include <sstream>
using namespace movement;
namespace {
struct Result {
  Id answered, next, exact, six, first;
  Result(Reply a, Reply ref)
      : answered(a.front() != no_word), next(a.front() == ref.front()),
        exact(a == ref), six(exact && ref.back()), first(a.front()) {}
};
struct Counter {
  Id n = 0, changed = 0, delta = 0, gain = 0, loss = 0, complete_gain = 0,
     complete_loss = 0, six_gain = 0, six_loss = 0, helped = 0, hurt = 0,
     pages = 0;
  int page_gain = 0;
  bool active = false;
  void add(const Result &a, const Result &b) {
    ++n;
    bool m = a.first != b.first;
    active |= m;
    changed += m;
    delta += a.next != b.next;
    gain += a.next > b.next;
    loss += a.next < b.next;
    page_gain += int(a.next) - int(b.next);
    complete_gain += a.exact > b.exact;
    complete_loss += a.exact < b.exact;
    six_gain += a.six > b.six;
    six_loss += a.six < b.six;
  }
  void close() {
    helped += page_gain > 0;
    hurt += page_gain < 0;
    pages += active;
    active = false;
    page_gain = 0;
  }
  void emit(std::ostream &out, const std::string &subset,
            const std::string &method, const std::string &base) const {
    out << subset << '\t' << method << '\t' << base;
    for (Id i : {n, changed, gain, loss, complete_gain, complete_loss, six_gain,
                 six_loss, pages, helped, hurt})
      out << '\t' << i;
    out << '\n';
  }
};
constexpr Id default_base = narrow_rules + tied_rules;
constexpr Id choices = default_base + 3;
std::string label(Id i) {
  if (i < narrow_rules)
    return narrow_names[i];
  if (i == default_base)
    return "literal";
  if (i == default_base + 1)
    return "all_third";
  if (i == default_base + 2)
    return "all_first";
  Id k = i - narrow_rules;
  std::string kind = fallback_names[k / forms];
  return k % forms ? kind + "_" + tie_names[k % forms - 1] : kind;
}
struct Group {
  std::array<Counter, default_base> from_literal{};
  std::array<Counter, tied_rules> from_first{};
  std::array<Counter, tied_rules> from_second{};
  std::array<Counter, tied_rules> from_fallback{};
  Counter r2, initial, final, first, tied_vs_shorter;
  void add(const std::vector<Result> &h) {
    auto &base = h[default_base];
    for (Id i = 0; i < default_base; ++i)
      from_literal[i].add(h[i], base);
    for (Id i = 0; i < tied_rules; ++i) {
      Id trial = narrow_rules + i;
      Id fallback = trial - i % forms;
      from_fallback[i].add(h[trial], h[fallback]);
      from_first[i].add(h[trial], h[fallback + 1]);
      from_second[i].add(h[trial], h[fallback + 2]);
    }
    r2.add(h[r2_third], h[r2_first]);
    initial.add(h[Narrow::initial], h[default_base + 1]);
    final.add(h[Narrow::final], h[default_base + 1]);
    first.add(h[r2_first], h[default_base + 2]);
    tied_vs_shorter.add(h[narrow_rules + 3], h[narrow_rules + forms * 2]);
  }
  void close() {
    for (auto &c : from_literal)
      c.close();
    for (auto &c : from_first)
      c.close();
    for (auto &c : from_second)
      c.close();
    for (auto &c : from_fallback)
      c.close();
    for (auto p : {&r2, &initial, &final, &first, &tied_vs_shorter})
      p->close();
  }
  void emit(std::ostream &o, const std::string &group) const {
    for (Id i = 0; i < default_base; ++i)
      from_literal[i].emit(o, group, label(i), "literal");
    for (Id i = 0; i < tied_rules; ++i) {
      Id trial = narrow_rules + i;
      Id fallback = trial - i % forms;
      if (i % forms)
        from_fallback[i].emit(o, group, label(trial), label(fallback));
      if (i % forms == 2 || i % forms == 3)
        from_first[i].emit(o, group, label(trial), label(fallback + 1));
      if (i % forms == 3)
        from_second[i].emit(o, group, label(trial), label(fallback + 2));
    }
    r2.emit(o, group, "r2_third", "r2_first");
    initial.emit(o, group, "initial", "all_third");
    final.emit(o, group, "final", "all_third");
    first.emit(o, group, "r2_first", "all_first");
    tied_vs_shorter.emit(o, group, "order_third", "shorter");
  }
};
struct Scorer {
  Rows local, other, prompts;
  std::vector<StrictResult> strict;
  std::vector<TieResult> tied;
  Id s = 0, t = 0;
  std::map<std::string, Group> summaries;
  std::vector<Result> h;
  explicit Scorer(const Path &dir, const Path &index, const std::string &side)
      : local(index / (side + ".text")),
        other(index / (side == "simple" ? "en.text" : "simple.text")),
        prompts(dir / "given"), strict(read<StrictResult>(dir / "narrow")),
        tied(read<TieResult>(dir / "tied")) {
    h.reserve(choices);
  }
  void position(Id at, const Receipt &e, bool clean) {
    std::array<Id, choices> votes;
    Id base = e.origin[literal];
    votes.fill(base);
    votes[default_base + 1] = e.origin[third];
    votes[default_base + 2] = e.origin[first];
    bool eligible = s < strict.size() && strict[s].at == at;
    if (eligible) {
      require(strict[s].literal_site == base && strict[s].width == e.width,
              "changed strict baseline");
      std::ranges::copy(strict[s++].origin, votes.begin());
    }
    require(votes[r2_third] == e.origin[two_after], "unrecorded R2 change");
    bool tie = t < tied.size() && tied[t].at == at;
    if (tie) {
      require(tied[t].literal_site == base && tied[t].width == e.width,
              "changed tie baseline");
      std::ranges::copy(tied[t++].origin, votes.begin() + narrow_rules);
    }
    auto ref = prompts.after(at);
    h.clear();
    Result initial((base & away ? other : local).after(base & ~away), ref);
    for (Id site : votes) {
      if (site == base)
        h.push_back(initial);
      else
        h.emplace_back((site & away ? other : local).after(site & ~away), ref);
    }
    summaries["all"].add(h);
    if (clean)
      summaries["clear"].add(h);
    if (tie)
      summaries["eligible_tie"].add(h);
    if (eligible)
      summaries["eligible_strict"].add(h);
  }
  void run(const Path &dir) {
    std::ifstream pages(dir / "pages.tsv");
    std::ifstream answers(dir / "answers", std::ios::binary);
    answers.exceptions(std::ios::badbit | std::ios::failbit);
    std::string line;
    std::getline(pages, line);
    for (Id i = 0; i < prompts.pages(); ++i) {
      std::getline(pages, line);
      std::istringstream reader(line);
      Id page, length, ok, short_only;
      require(bool(reader >> page >> length >> ok >> short_only) && i == page &&
                  length == prompts.row(i).size(),
              "invalid page numbers");
      for (Id j = 0; j < length; ++j) {
        Receipt e{};
        answers.read(reinterpret_cast<char *>(&e), sizeof(e));
        position(prompts.starts[i] + j, e, ok && short_only);
      }
      for (auto &[_, group] : summaries)
        group.close();
    }
    require(s == strict.size() && t == tied.size(), "unreplayed decisions");
    std::ofstream out(dir / "refine.tsv");
    out.exceptions(std::ios::badbit | std::ios::failbit);
    out << "subset\tmethod\tbase\tn\tchanged\tgain\tloss\texact_gain\texact_"
           "loss\tsix_gain\tsix_loss\tchanged_pages\thelped\thurt\n";
    for (auto &[name, group] : summaries)
      group.emit(out, name);
    out.close();
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 4, "expected indexes, prompts and edition");
  Scorer score(argv[2], argv[1], argv[3]);
  score.run(argv[2]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
