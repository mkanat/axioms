// Test the paper's two-sided positional constraints inside a generated reply.
#include "gaps.hpp"
#include "unrelated.hpp"
using namespace history;
using namespace history::placements;

struct Survey {
  Choice both, side;
  void write(prose::Binary &out, Group group, Id n, Id arm, View proposal) {
    Id prefix = proposal.size() - horizon;
    both.reset();
    for (Id i = prefix; i + 1 < proposal.size() && proposal[i + 1]; ++i)
      if (group.first.letters[proposal[i]] && !group.count(proposal[i]))
        both.consider(group, proposal, i, true, true);
    if (both.voters.empty())
      return;
    auto [p, votes] = both.winner();
    auto single = [&](bool left) {
      side.reset();
      side.consider(group, proposal, prefix + both.position, left, !left);
      return side.winner().first;
    };
    out.add(Slot{n, arm, both.position, p, both.left, both.right,
                 Id(both.voters.size()), votes, group.count(group.words[p]),
                 single(true), single(false)});
  }
};

void run(const Files &f) {
  File<Id> train(f.index() / "text"), permuted(f.source("permuted"));
  Records<Reply> one(f.table("literal", "one"));
  Records<Counterpart> sources(f.source("sources"));
  Input in(f);
  Gaps prior(in.letters), same(in.letters), shuffled(in.letters),
      other(in.letters);
  Unrelated foreign(f, train.view());
  prose::Binary out(f.path("slots"));
  Survey survey;
  Id n = 0;
  std::vector<Id> proposed;
  for (Id r = 0; r < in.rows(); ++r) {
    Id start = in.first(r);
    if (in.initial(r)) {
      prior.clear();
      shuffled.clear();
    }
    same.clear();
    foreign.start(sources.get(), other);
    auto exterior = train.view().first(foreign.next);
    auto control = permuted.view().first(start);
    proposed.clear();
    for (Id p = start; p < in.stop(r); ++p, ++n) {
      auto visible = in.text.first(p + 1);
      same.add(visible, p, p + 1, r);
      Tail answer = one.get().answer(train.view(), true);
      proposed.push_back(visible.back());
      if (answer[0] == missing || !answer[1])
        continue;
      proposed.insert(proposed.end(), answer.begin(), answer.end());
      survey.write(out, {prior, nullptr, visible}, n, Earlier, proposed);
      survey.write(out, {same, nullptr, visible}, n, Within, proposed);
      survey.write(out, {prior, &same, visible}, n, Joint, proposed);
      survey.write(out, {shuffled, nullptr, control}, n, Permuted, proposed);
      survey.write(out, {other, nullptr, exterior}, n, Outside, proposed);
      proposed.resize(proposed.size() - horizon);
    }
    prior.add(in.text.first(in.stop(r)), start, in.stop(r), r);
    shuffled.add(permuted.view().first(in.stop(r)), start, in.stop(r), r);
    if ((r + 1) % 50000 == 0)
      std::cerr << "Rows " << r + 1 << " cuts " << n << '\n';
  }
  require(n == in.tokens(), "Incomplete slot scan");
  out.close();
  one.close();
  sources.close();
}
int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  run(Files(argv[1], argv[2], argv[3], argv[4]));
}
