// The replies are fixed inputs. Labels are consulted only for these tables.
#include "linked.hpp"
#include <iostream>
#ifdef SHARED_TITLES
#include "../../combined/checks/title_probe.hpp"
#endif

namespace {
using namespace references;

struct Study {
  Source s;
  Text source, target;
  File<Literal> one;
  File<Id> pages, training, overlap;
  File<Result> original;
  File<Written> support, published;
  File<Addition> additions;
  Labels a, b;
  Titles titles;
  Observations review;
  std::vector<Query> questions;
  std::map<Id, Links> examples;

  Study(Source input, Path outputs, Path labels)
      : s(input), source(s.index()), target(s.target()),
        one(s.table("literal", "one")), pages(s.target() / "pages"),
        training(s.dir() / "train" / "pages"),
        overlap(s.table("overlap", "rows")), original(name(s, "one", "all")),
        support(output(s) / "support" / (s.split + ".whole.replies")),
        published(outputs / (s.split + ".replies")),
        additions(outputs / (s.split + ".additions")),
        a(labels / s.split, target), b(labels / "train", source),
        titles(labels / (s.split == "dev" ? "dev.targets" : "targets")),
        review(std::filesystem::file_size(s.index() / "counts") / sizeof(Id) -
                   1,
               titles, target.words.view(), source.words.view()) {}

  void prepare() {
    Id k = 0, p = 0, j = 0, row = 0;
    auto add = [&](const Pair &d, Id mask, const Reply &reply) {
      Id i = d.number;
      while (target.starts[row + 1] - row - 3 <= i)
        ++row;
      Id u = one[i].whole;
      Id src = source.row_at(d.p), literal = source.row_at(u);
      Id cut = i + row + 3;
      Span visible = target.words.view().subspan(target.starts[row],
                                                 cut - target.starts[row]);
      require(spell(moved(source.words.view(), d), visible) == reply &&
                  d.x + d.w <= visible.size() &&
                  d.p + 1 + d.h + d.v < source.starts[src + 1],
              "Reply does not match its source");
      examples.try_emplace(src);
      examples.try_emplace(literal);
      questions.push_back({d, mask, row, pages[row], src, training[src],
                           literal, u, source.starts[src],
                           source.starts[src + 1] - 1,
                           !overlap[2 * row] && !overlap[2 * row + 1]});
    };
    for (auto &r : original.view()) {
      if (!r.moves())
        continue;
      while (j < additions.size() && additions[j].d.number < r.pair.number)
        ++j;
      Id mask = raw_group;
      if (k < support.size() && support[k].number == r.pair.number) {
        mask |= supported_group | combined_group;
        require(support[k++].proposal == r.chosen, "Changed support");
      } else if (j == additions.size() ||
                 additions[j].d.number != r.pair.number ||
                 additions[j].origin != longer_choice)
        mask |= declined_group;
      add(r.pair, mask, r.chosen);
    }
    require(k == support.size(), "Missing supported decision");
    row = 0;
    for (auto &r : additions.view()) {
      Id mask = added_group | combined_group;
      mask |= r.origin == longer_choice ? confirm_group : proposal_group;
      add(r.d, mask, r.proposal);
    }
    std::ranges::sort(questions, {}, [](const Query &q) { return q.d.number; });
    for (auto &q : questions) {
      if (!(q.mask & combined_group))
        continue;
      require(published[p].number == q.d.number &&
                  published[p].proposal ==
                      spell(moved(review.train, q.d),
                            target.row(q.row).first(q.cut() -
                                                    target.starts[q.row])),
              "Changed after issue");
      ++p;
    }
    require(p == published.size(), "Missing published move");
  }

  template <class Observe>
  void run(const std::string &prefix, Observe observe) {
    prepare();
    for (auto &[row, labels] : examples)
      labels = b.read(row);
    Id next = 0;
    Links line;
    EarlierLinks history;
    for (auto &q : questions) {
      while (next <= q.row) {
        line = a.read(next);
        history.observe(pages[next], review.prompt, line);
        ++next;
      }
      review.origin(q, line, history, target.starts[q.row],
                    target.starts[q.row + 1] - 1);
      review.consider(q, line, examples.at(q.source_row),
                      examples.at(q.literal_row));
    }
    auto &same = review.same;
    std::cout << questions.size() << " questions including overlaps, "
              << examples.size() << " training paragraphs, "
              << same.outcomes.size() << " equal displays, "
              << same.names.size() << " distinct\n"
              << std::flush;
    questions.clear();
    examples.clear();
    same.collect(b, training, observe);
    same.score();
    review.save(prefix);
  }
};
} // namespace

int main(int argc, char **argv) try {
#ifdef SHARED_TITLES
  // The separate audit can listen to the same sequential read. Its inputs
  // and outputs have no role in constructing our displays or comparisons.
  require(argc == 8, "Include the two paths for the title audit");
  TitleProbe audit(argv[6], argv[7]);
  Study({argv[1], argv[2]}, argv[3], argv[4])
      .run(argv[5], [&](Span d, Id k, Id p) { audit.add(d, k, p); });
  audit.finish();
#else
  require(argc == 6, "Expected base, split, directory, labels and output stem");
  Study({argv[1], argv[2]}, argv[3], argv[4]).run(argv[5], [](Span, Id, Id) {});
#endif
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
