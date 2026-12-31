#include "rules.hpp"
#include <bit>
namespace {
using namespace recurrent;
static_assert(std::endian::native == std::endian::little);
constexpr Id limit = 36;
using Draft = std::array<Id, limit>;
struct Free {
  Engine &engine;
  Row source;
  Words visible;
  std::array<Draft, count> replies{};

  void extend(const Advice2 &proposal, Origin o, Row methods, Id depth) {
    std::map<Id, Words> branches;
    for (auto i : methods) {
      Id w = replies[i][depth] = proposal.words[i];
      if (w != pass && w != end && depth + 1 < limit)
        branches[w].push_back(i);
    }
    for (auto &[w, list] : branches) {
      visible.push_back(w);
      auto point = o;
      point.extend(source, visible);
      extend(engine.ask(source, visible, point), point, list, depth + 1);
      visible.pop_back();
    }
  }
  void output(const Advice2 &question, Origin o, Id page, const Alphabet &words,
              std::ostream &out) {
    Words branches;
    for (Id i = 0; i < count; ++i) {
      replies[i].fill(pass);
      if (i != original)
        branches.push_back(i);
    }
    auto q = o.a + visible.size() - o.b;
    for (Id j = 0; j < limit; ++j)
      if (!(replies[original][j] = at(source, q + j)))
        break;
    extend(question, o, branches, 0);
    for (Id m = 0; m < count; ++m) {
      auto &r = replies[m];
      auto p =
          std::ranges::find_if(r, [](Id x) { return x == end || x == pass; });
      auto stop = p == r.end() ? "limit" : *p == end ? "end" : "pass";
      out << page << '\t' << visible.size() << '\t' << labels[m] << '\t' << stop
          << '\t' << words.show(r) << '\n';
    }
  }
};

void run(Engine &engine, const Alphabet &vocabulary, const Path &input,
         const std::string &prefix) {
  Alphabet words = vocabulary;
  bool prompts = input.extension() == ".prompts";
  std::ifstream questions(input);
  std::ofstream outcomes(prefix + ".answers", std::ios::binary),
      names(prefix + ".labels"), longer(prefix + ".free.tsv");
  longer << "page\tcut\tmethod\tstop\twords\n";
  for (Id i = 0; i < count; ++i)
    names << (i ? " " : "") << labels[i];
  names << '\n';
  Words a, p;
  Origin o;
  Id page = pass, n = 0;
  for (std::string line; std::getline(questions, line);) {
    auto [field, value] = pair_text(line);
    if (prompts) {
      page = n;
      a = words.read(field);
      p = words.read(value);
      o = align(a, p);
    } else if (field == "+") {
      check(page != pass && !value.empty(), "Invalid request");
      p.push_back(words.id(value));
      o.extend(a, p);
    } else {
      page = std::stoul(field);
      a = words.read(value);
      p.clear();
      o = {};
    }
    auto q = engine.ask(a, p, o);
    std::array<Id, 10> status{page,
                              Id(p.size()),
                              q.prior.d,
                              q.prior.mask(),
                              Id(q.added.required),
                              q.added.long_count,
                              q.added.short_count,
                              q.shown.d,
                              q.shown.form,
                              q.shown.proposed};
    for (Row values : {Row(status), Row(q.words)})
      outcomes.write(reinterpret_cast<const char *>(values.data()),
                     values.size_bytes());
    if (prompts || p.empty() || p.size() == 4 || p.size() == 8) {
      Free draft{engine, a, p};
      draft.output(q, o, page, words, longer);
    }
    ++n;
  }
  for (auto f : {&outcomes, &names, &longer}) {
    f->close();
    check(f->good(), "Incomplete output");
  }
  check(n && questions.eof(), "Bad questions");
  words.save(prefix + ".words");
  std::cerr << prefix << " " << n << " replies\n";
}
} // namespace
int main(int argc, char **argv) try {
  check(argc >= 4 && argc % 2 == 0,
        "Expected training file, questions and destination");
  Alphabet vocabulary;
  auto samples = train(argv[1], vocabulary);
  Engine engine(samples, vocabulary);
  for (int i = 2; i < argc; i += 2)
    run(engine, vocabulary, argv[i], argv[i + 1]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
