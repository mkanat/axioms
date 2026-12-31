// Hand-built text with a novel spelling at the only free position.
// No downloaded data or precomputed ballots are needed.
#include "exchange/transfer.hpp"
#include "live.hpp"
#include <tuple>

namespace {
using namespace prose;
struct Fixture {
  std::vector<Id> text{0, 0};
  std::vector<Id> offsets, positions;

  explicit Fixture(const std::vector<std::vector<Id>> &paragraphs) {
    std::vector<std::vector<Id>> lists(15);
    for (auto &row : paragraphs) {
      for (Id x : row) {
        lists.at(x).push_back(text.size());
        text.push_back(x);
      }
      text.push_back(0);
    }
    for (auto &list : lists) {
      offsets.push_back(positions.size());
      auto key = [&](Id p) { return std::tuple{text[p - 1], text[p - 2], p}; };
      std::ranges::sort(list, {}, key);
      positions.insert(positions.end(), list.begin(), list.end());
    }
    offsets.push_back(positions.size());
  }
};

void check(Span prompt, Literal a, const Fixture &f) {
  using namespace joint_writer;
  Live live(f.text, f.offsets, f.positions);
  auto earlier = live.rare_evidence(prompt, a.width);
  auto free = live.gap_evidence(prompt, a.width);
  for (bool whole : {false, true}) {
    auto selected = whole ? selected_six : selected_next;
    Id one = live.rare(prompt, a.width, a.first_votes, a.votes, a.flags, whole);
    Id two = live.gap(prompt, a.width, a.first_votes, a.votes, a.flags, whole);
    Id both =
        live.complete(prompt, a.width, a.first_votes, a.votes, a.flags, whole);
    Id rare = apply(earlier, a)[selected.anchored];
    Id gap = ::gap::choose(free, a, whole)[selected.single_gap];
    require(one == rare && two == (gap ? gap + 1 : 0), "Disjoint readers");
    require(both == combine(f.text, one, two, selected.order, whole),
            "Joint reader");
  }
}
void different_spelling() {
  Fixture f({{5, 1, 2, 4, 2, 6, 7, 8, 9, 10}, {5, 1, 3, 4, 3, 6, 7, 8, 9, 10}});
  std::array<Id, 4> prompt{5, 1, 99, 4};
  Literal one{1, 2, 2, 5, 1, 5, 1, 7};
  check(prompt, one, f);
  joint_writer::Live reader(f.text, f.offsets, f.positions);
  auto rare = reader.rare_evidence(prompt, 1);
  auto best = rare.options[joint_writer::priority];
  require(rare.offset == 3 && best.rank == 17 && best.site == 6 &&
              best.votes == 1 && best.total == 2 && best.tied,
          "Earlier observations and ties");
  auto row = reader.gap_evidence(prompt, 1);
  auto observed = row.choices[gap::joint];
  require(observed.n == 2 && observed.length == 4 && observed.d == 2 &&
              observed.column == 5 && observed.whole == 5 &&
              observed.flags == 7,
          "Length and one difference");
  gap::Election election{{{5, 4, 2}, {16, 4, 2}}};
  placement::Vote ballot(f.text, f.offsets);
  auto accepted = ballot.decide(0, prompt, observed, election,
                                [](Id p) { return Id(p > 5); });
  auto rejected =
      ballot.decide(0, prompt, observed, election, [](Id) { return 0u; });
  for (auto r : {accepted.whole, accepted.column})
    require(r && r->accepted() && r->x == 99 && r->frequency == 0 &&
                r->exact.varied() &&
                r->transferred(f.text) == Reply{99, 6, 7, 8, 9, 10},
            "Transfer across articles");
  require(rejected.whole && !rejected.whole->accepted(), "Single article");
  std::array<Id, 4> final{5, 1, 2, 99};
  auto last = reader.gap_evidence(final, 0);
  require(last.choices[gap::joint].empty() &&
              last.choices[gap::final].length == 4 &&
              last.choices[gap::final].d == 1,
          "Unknown final Mass");
}
void boundaries() {
  using namespace joint_writer;
  Fixture f({{5, 1, 2, 4}, {5, 1, 3, 4}});
  std::array<Id, 4> x{5, 1, 99, 4};
  Live live(f.text, f.offsets, f.positions);
  auto a = live.rare_evidence(x, 1).options[priority];
  require(a.site == 6 && a.votes == 2 && !f.text[a.site], "Known End");
  require(live.gap_evidence(x, 1).choices[::gap::joint].whole == 5,
          "Shared End");
  require(combine(f.text, 6, 11, agree_both, true) == 11 &&
              combine(f.text, 0, 6, accept_either, false) == 6 &&
              combine(f.text, 0, 6, agree_both, false) == 0 &&
              combine(f.text, 2, 7, agree_both, false) == 7 &&
              combine(f.text, 2, 7, agree_both, true) == 0,
          "Agreement by horizon");
  for (std::vector<Id> invalid : std::vector<std::vector<Id>>{{}, {5, 0, 4}}) {
    bool checked = false;
    try {
      (void)live.complete(invalid, 0, 0, 0, 0, false);
    } catch (const std::invalid_argument &) {
      checked = true;
    }
    require(checked, "Reject empty or terminated prompt");
  }
}
} // namespace
int main() {
  different_spelling();
  boundaries();
}
