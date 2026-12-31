// Reverse the order. Let training positions decide where to look for a
// placement first. Count only donors observable at this opening.
#include "roles.hpp"
#include "gaps.hpp"
#include "unrelated.hpp"
using namespace history;
using namespace history::placements;
using namespace history::roles;

struct MarksAt {
  Id strict = 0, past = 0, future = 0, adjacent = 0, displaced = 0;
  MarksAt(const Tail &reply, const std::vector<Tail> &panel, Marks letters) {
    std::array<Id, horizon> eligible{};
    Id size = 0;
    for (Id k = 0; k + 1 < horizon && reply[k + 1]; ++k) {
      if (!letters[reply[k]])
        continue;
      Id bit = 1u << k;
      eligible[size++] = bit;
      for (auto &other : panel) {
        if (!letters[other[k]] || other[k] == reply[k] ||
            other[k + 1] != reply[k + 1] || (k && other[k - 1] != reply[k - 1]))
          continue;
        adjacent |= bit;
        bool left = std::equal(reply.begin(), reply.begin() + k, other.begin());
        bool right = std::equal(reply.begin() + k + 1, reply.end(),
                                other.begin() + k + 1);
        if (left)
          past |= bit;
        if (right)
          future |= bit;
        if (left && right)
          strict |= bit;
      }
    }
    for (Id j = 0; j < size; ++j)
      if (strict & eligible[j])
        displaced |= eligible[(j + 1) % size];
  }
};

struct Roles {
  std::array<Choice, Rules> vote;
  prose::Binary out, revised;
  std::vector<Tail> panel;
  std::vector<Id> proposal;
  explicit Roles(const Files &f)
      : out(f.path("roles")), revised(f.path("J-elected")) {}
  void search(Group source, Id n, const MarksAt &mark, Id first) {
    bool joint = first == Article;
    Id eligible = joint ? mark.adjacent | mark.displaced : mark.strict;
    if (!eligible)
      return;
    std::array<Id, Rules> filters{};
    filters[first] = mark.strict;
    if (joint) {
      filters[Repeated] = filters[Left] = filters[Reaches] = mark.strict;
      filters[Past] = mark.past;
      filters[Future] = mark.future;
      filters[Adjacent] = mark.adjacent;
      filters[Rotate] = mark.displaced;
    }
    for (Id m = 0; m < Rules; ++m)
      if (filters[m])
        vote[m].reset();
    for (Id k = 0; k + 1 < horizon; ++k) {
      Id bit = 1u << k;
      if (!(eligible & bit))
        continue;
      Id i = proposal.size() - horizon + k;
      if (source.count(proposal[i]))
        continue;
      source.matching(key(proposal[i - 1], proposal[i + 1]), [&](Id p) {
        Id a = 1, b = 1;
        while (a < i && source.words[p - a - 1] == proposal[i - a - 1])
          ++a;
        while (i + b + 1 < proposal.size() && proposal[i + b + 1] &&
               p + b + 1 < source.words.size() &&
               source.words[p + b + 1] == proposal[i + b + 1])
          ++b;
        Id mass = source.words[p];
        for (Id m = 0; m < Rules; ++m) {
          if (!(filters[m] & bit) ||
              (m == Repeated && source.count(mass) < 2) ||
              (m == Reaches && a <= k))
            continue;
          Choice::Rank rank =
              m == Left ? Choice::Rank{a, b, 0, horizon - k}
                        : Choice::Rank{a + b, std::min(a, b), a, horizon - k};
          auto &choice = vote[m];
          if (rank < choice.rank)
            continue;
          if (choice.rank < rank) {
            choice.rank = rank;
            choice.position = k;
            choice.left = a;
            choice.right = b;
            choice.voters.clear();
          }
          choice.voters.emplace_back(mass, p);
        }
      });
    }
    for (Id m = 0; m < Rules; ++m) {
      auto &choice = vote[m];
      if (!filters[m] || choice.voters.empty())
        continue;
      Id p = choice.winner().first;
      if (source.count(source.words[p]) < 2)
        continue;
      out.add(Placement{n, m, choice.position, p, choice.left, choice.right,
                        mark.strict != mark.displaced});
      if (m == Elected) {
        Tail answer;
        std::copy(proposal.end() - horizon, proposal.end(), answer.begin());
        answer[choice.position] = source.words[p];
        revised.add(prose::Written{n, answer});
      }
    }
  }
};

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  Input in(f);
  File<Id> train(f.index() / "text"), permuted(f.source("permuted")),
      sites(f.table("literal", "one.witnesses")),
      variation(f.source("mobility"));
  File<prose::Written> elected(f.source("J-full"));
  Records<Reply> one(f.table("literal", "one"));
  Records<Counterpart> sources(f.source("sources"));
  Gaps prior(in.letters), same(in.letters), shuffled(in.letters),
      other(in.letters);
  Unrelated foreign(f, train.view());
  Id n = 0;
  size_t at = 0, j = 0;
  Roles roles(f);
  auto &a = roles.proposal;
  for (Id r = 0; r < in.rows(); ++r) {
    Id start = in.first(r);
    if (in.initial(r)) {
      prior.clear();
      shuffled.clear();
    }
    same.clear();
    foreign.start(sources.get(), other);
    auto outside = train.view().first(foreign.next);
    auto control = permuted.view().first(start);
    a.clear();
    for (Id p = start; p < in.stop(r); ++p, ++n) {
      auto visible = in.text.first(p + 1);
      same.add(visible, p, p + 1, r);
      a.push_back(visible.back());
      auto t = one.get();
      bool changed = j < elected.size() && elected[j].number == n;
      require(!changed || t.count() >= 2, "Unwitnessed tie change");
      require(at + t.count() <= sites.size(), "Truncated panel");
      if (t.count() < 2 || (!changed && !(variation[n] & (31u << 5)))) {
        at += t.count();
        continue;
      }
      roles.panel.clear();
      for (Id site : sites.view().subspan(at, t.n))
        roles.panel.push_back(read(train.view(), site));
      at += t.n;
      auto original = t.answer(train.view(), true);
      MarksAt marks(original, roles.panel, in.letters);
      require(marks.strict == ((variation[n] >> 10) & 31) &&
                  marks.adjacent == ((variation[n] >> 5) & 31),
              "Training marks disagree");
      a.insert(a.end(), original.begin(), original.end());
      Group joint{prior, &same, visible};
      roles.search(joint, n, marks, Article);
      roles.search({prior, nullptr, visible}, n, marks, Prior);
      roles.search({same, nullptr, visible}, n, marks, Same);
      roles.search({shuffled, nullptr, control}, n, marks, Shuffled);
      roles.search({other, nullptr, outside}, n, marks, Other);
      if (changed) {
        auto &answer = elected[j++].proposal;
        std::copy(answer.begin(), answer.end(), a.end() - horizon);
        roles.search(joint, n, MarksAt(answer, roles.panel, in.letters),
                     Elected);
      } else {
        roles.search(joint, n, marks, Elected);
      }
      a.resize(a.size() - horizon);
    }
    prior.add(in.text.first(in.stop(r)), start, in.stop(r), r);
    shuffled.add(permuted.view().first(in.stop(r)), start, in.stop(r), r);
    if ((r + 1) % 50000 == 0)
      std::cerr << "Rows " << r + 1 << " cuts " << n << '\n';
  }
  require(n == in.tokens() && at == sites.size() && j == elected.size(),
          "Incomplete role observations");
  one.close();
  sources.close();
  roles.out.close();
  roles.revised.close();
}
