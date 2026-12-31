// Combine previously recorded replies without opening any new training panel.
#include "evaluate.hpp"
#include "roles.hpp"
#include "selection.hpp"
#include "tie.hpp"

using namespace history;

namespace {
enum Source { E, P, J, S, U, T, Sources };
constexpr std::array<ties::Method, Sources> rules{
    ties::PriorFull,   ties::WithinFull, ties::Full,
    ties::ShuffleFull, ties::OtherFull,  ties::TrainAny};
constexpr std::array<const char *, Sources> names{"E", "P", "J", "S", "U", "T"};
constexpr std::array<std::pair<Source, Source>, 4> contrasts{
    {{J, P}, {J, E}, {E, S}, {E, U}}};
using Draw = std::array<Tail, Sources>;

struct Layers {
  File<ties::Pick> votes;
  File<roles::Placement> roles;
  File<prose::Written> phrase;
  size_t i = 0, j = 0, k = 0;
  Report out;
  Id groups;

  explicit Layers(const Files &f)
      : votes(f.source("ties")), roles(f.source("roles")),
        phrase(f.source("J-phrase")) {
    for (std::string key : {"all.", "separate.", "interior.", "initial."}) {
      for (Id n = E; n < T; ++n)
        out.insert(key + names[n]);
      for (auto [x, y] : contrasts)
        out.insert(key + names[x] + ".over-" + names[y]);
      out.insert(key + "J.over-tie");
      out.insert(key + "J.elected");
      out.insert(key + "J.phrase");
    }
    groups = out.rows.size();
    for (auto [x, y] : contrasts)
      for (std::string scope : {"neither", "left", "right", "both", "matched"})
        out.insert(scope + "." + names[x] + ".over-" + names[y]);
  }

  Draw tied(Id n, Tail original, View train) {
    Draw y;
    y.fill(original);
    while (i < votes.size() && votes[i].number == n) {
      const auto &v = votes[i++];
      Tail row = read(train, v.origin);
      for (Id r = 0; r < Sources; ++r)
        if (v.methods & (Wide{1} << rules[r]))
          y[r] = row;
    }
    return y;
  }

  void observe(Id n, Id p, Exposure e, const Target &t, const Alternatives &a,
               const Evaluation &input) {
    Draw y = tied(n, a.one.column, input.original.view());
    Tail voted = y[J];
    std::array<const Ballot *, T> direct{&a.prior, &a.same, &a.joint,
                                         &a.shuffle, &a.other};
    std::array<bool, T> eligible{};
    for (Id r = E; r < T; ++r) {
      eligible[r] = applies(direct[r]->reply, a.one.reply);
      if (eligible[r])
        y[r] = direct[r]->column;
    }
    if (e.initial)
      require(y[E] == y[T] && y[S] == y[T] && y[U] == y[T] && y[P] == y[J],
              "First paragraph differs without history");
    Tail changed = y[J], restricted = y[J];
    while (j < roles.size() && roles[j].number == n) {
      const auto &q = roles[j++];
      if (q.rule != roles::Elected || eligible[J])
        continue;
      require(q.donor <= p && q.position + 1 < horizon &&
                  changed[q.position] != input.in.text[q.donor],
              "Unseen or unchanged placement");
      changed[q.position] = input.in.text[q.donor];
    }
    if (k < phrase.size() && phrase[k].number == n) {
      const Tail &offer = phrase[k++].proposal;
      if (!eligible[J] && voted == a.one.column && offer[0] != voted[0])
        restricted = offer;
    }

    auto result = [&](Source r) { return Result(y[r], t); };
    bool interior = e.visible >= 8 && t.remaining >= 8 && !e.centered &&
                    input.in.letters[t.gold[0]] &&
                    input.in.letters[input.in.text[p]] &&
                    input.in.letters[input.in.text[p - 1]];
    Id label = 0;
    for (bool use : {true, e.clear && e.separate, interior, e.initial}) {
      if (use) {
        for (Id r = E; r < T; ++r)
          out[label++].add(t, result(T), Result(y[r], t));
        for (auto [x, z] : contrasts)
          out[label++].add(t, result(z), result(x));
        out[label++].add(t, Result(voted, t), result(J), eligible[J]);
        out[label++].add(t, result(J), Result(changed, t), changed != y[J]);
        out[label++].add(t, result(J), Result(restricted, t),
                         restricted != y[J]);
      } else {
        label += groups / 4;
      }
    }
    for (auto [x, z] : contrasts) {
      auto &left = direct[x]->reply, &right = direct[z]->reply;
      Id subset = eligible[x] + 2 * eligible[z];
      out[label + subset].add(t, result(z), result(x));
      if (subset == 3 && left.width == right.width && left.n == right.n)
        out[label + 4].add(t, result(z), result(x));
      label += 5;
    }
  }
  void save(const Files &f) {
    require(i == votes.size() && j == roles.size() && k == phrase.size(),
            "Unread replies");
    out.save(f.path("layers.tsv"));
  }
};
} // namespace

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  Evaluation input(f);
  Layers study(f);
  input.visit([&](Id n, Id p, Exposure e, const Target &t,
                  const Alternatives &a,
                  const Local &) { study.observe(n, p, e, t, a, input); });
  study.save(f);
}
