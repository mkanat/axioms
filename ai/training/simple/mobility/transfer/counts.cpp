// Count common tied alternatives irrespective of an origin and at three
// different positions relative to the same terminal Collection.
#include "refine.hpp"
using namespace movement;
namespace {
struct Case {
  Id at, width, n, end;
  Id baseline, any, before, farther, after, shorter;
};
static_assert(sizeof(Case) == sizeof(Id) * 10);
struct Counts {
  const Sources &data;
  const Lexicon &lex;
  const Rows &prompts;
  Words frequency, before, farther, after, literal, touched, order;
  std::vector<TieResult> questions;
  std::vector<Case> choices;
  Counts(const Sources &d, const Lexicon &l, const Rows &r, const Path &dir)
      : data(d), lex(l), prompts(r), frequency(d.letters.size()),
        before(frequency.size()), farther(frequency.size()),
        after(frequency.size()), literal(frequency.size()),
        order(frequency.size()), questions(read<TieResult>(dir / "tied")),
        choices(questions.size()) {
    for (Id w : d.local.text)
      ++frequency[w];
    for (Id w : d.other.text)
      ++frequency[w];
    frequency[0] = d.local.pages() + d.other.pages();
  }
  void measure(Phrase y) {
    for (Id z : touched)
      before[z] = farther[z] = after[z] = 0;
    touched.clear();
    for (auto b : {&data.local, &data.other}) {
      sites(*b, y, [&](Id p) {
        Id a = b->text[p - trim(y).size()];
        if (a && ++before[a] == 1)
          touched.push_back(a);
        Id v = b->text[p + 1];
        if (++after[v] == 1)
          touched.push_back(v);
        if (v) {
          Id z = b->text[p + 2];
          if (++farther[z] == 1)
            touched.push_back(z);
        }
      });
    }
  }
  Words alternatives(const TieResult &q) {
    Text given = Text(prompts.text).subspan(q.at + 1 - q.width, q.width);
    Words seen;
    Id largest = 0;
    for (auto b : {&data.local, &data.other}) {
      auto range = b->ending(given);
      if (range.width != given.size())
        continue;
      for (Id p : b->sites(range)) {
        Id z = b->text[p + 1], site = b == &data.local ? p : p | away;
        if (!literal[z]) {
          order[z] = site;
          seen.push_back(z);
        } else
          order[z] = std::min(order[z], site);
        largest = std::max(largest, ++literal[z]);
      }
    }
    Words tied;
    for (Id z : seen) {
      if (literal[z] == largest)
        tied.push_back(z);
      literal[z] = 0;
    }
    require(tied.size() >= 2, "not a tied literal");
    std::ranges::sort(tied, {}, [&](Id z) { return order[z]; });
    return tied;
  }
  Phrase terminal(const TieResult &q) const {
    for (Id width = std::min(q.width, Id(3)); width > 0; --width) {
      auto y = phrase(Text(prompts.text).subspan(q.at + 1 - width, width));
      auto it = lex.by_y.find(y);
      if (it != lex.by_y.end() && !lex.links[it->second.front()].table)
        return y;
    }
    throw std::logic_error("unknown origin");
  }
  void choose() {
    std::map<Phrase, Words> ordered;
    for (Id i = 0; i < questions.size(); ++i)
      ordered[terminal(questions[i])].push_back(i);
    for (auto &[y, entries] : ordered) {
      measure(y);
      for (Id j : entries) {
        auto &q = questions[j];
        auto options = alternatives(q);
        auto best = [&](const Words &v) {
          return *std::ranges::max_element(options, {},
                                           [&](Id word) { return v[word]; });
        };
        Id base = options.front(), z = best(after),
           less = data.token(q.origin[2 * forms], 1);
        require(base == data.token(q.literal_site, 1) &&
                    z == data.token(q.origin[forms], 1),
                "previous decisions not reproduced");
        require(std::ranges::find(options, less) != options.end(),
                "different choice set");
        choices[j] = {q.at,
                      Id(trim(y).size()),
                      Id(options.size()),
                      std::ranges::find(options, 0U) != options.end(),
                      base,
                      best(frequency),
                      best(before),
                      best(farther),
                      z,
                      less};
      }
    }
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 4, "expected indexes, decisions and edition");
  Path index(argv[1]), dir(argv[2]);
  std::string side = argv[3];
  Sources data(index, side);
  Lexicon lex(index, side == "simple");
  Rows prompts(dir / "given");
  Counts study(data, lex, prompts, dir);
  study.choose();
  Output out(dir / "counts");
  for (auto &q : study.choices)
    out.add(q);
  out.close();
  std::cout << study.choices.size()
            << " literal ties independently recovered\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
