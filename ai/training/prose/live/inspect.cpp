// Live decisions from training positions and supplied Mass IDs. No request
// or withheld text files are opened. One input line is one nonempty prefix.
#include "../literal/live.hpp"
#include "../returns/find.hpp"
#include "../returns/support/decide.hpp"
#include "../returns/vote.hpp"
#include <iostream>
#include <sstream>

namespace {
using namespace returns;
using Words = std::vector<Id>;
struct Inspect {
  literal::live::Continuations literal;
  Text train;
  Spellings spellings;
  Earlier links;
  File<Id> pages;
  explicit Inspect(const Path &base)
      : literal(base), train(Source{base, "train"}.index()),
        spellings({base, "live"}), links({base, "train"}),
        pages(base / "prose" / "train" / "pages") {}

  void show(const Result &a, const Choice &votes) const {
    const auto &p = a.pair;
    std::cout << '[' << p.p << ',' << p.x << ',' << p.y << ',' << p.left << ','
              << p.right << ',' << +p.w << ',' << +p.v << ',' << +p.h << ','
              << +p.flags << ',' << a.n << ',' << a.votes << ',' << a.flags;
    for (auto v : {a.chosen, a.literal, a.late})
      for (auto w : v)
        std::cout << ',' << w;
    if (a.moves()) {
      auto s =
          support::confirm(train.words.view(), a, votes.sites,
                           [&](Id pos) { return pages[train.row_at(pos)]; });
      for (auto i : {s.same.sites, s.same.cross, s.place.sites, s.place.cross,
                     s.against, Id(support::allow(p, s))})
        std::cout << ',' << i;
    }
    std::cout << ']';
  }
  void inspect(const literal::Evidence &e, const Prompt &prompt,
               const Openings &open) const {
    auto d = e.record;
    std::cout << "[[" << d.width << ',' << d.sites << ',' << d.pages << ','
              << d.whole << ',' << d.votes << ',' << d.column << ','
              << d.first_votes << ',' << d.flags << ']';
    if (e.witnesses.empty() || d.width >= prompt.cut || open.empty()) {
      std::cout << ']';
      return;
    }
    auto text = train.words.view();
    Find lookup{text, spellings, links};
    std::vector<Pair> pairs;
    Choice votes;
    bool any = false;
    for (Id p : e.witnesses) {
      pairs.clear();
      lookup.pairs(prompt, open, d.width, p,
                   [&](const Pair &a) { pairs.push_back(a); });
      if (pairs.empty()) {
        Pair a{};
        a.h = horizon;
        a.p = p;
        votes.add(text, {a, after(text, p), false});
      } else {
        any = true;
        votes.add(text, nomination(text, pairs, Filter::joined).ballot);
      }
    }
    if (any) {
      for (auto method : {Voice::whole, Voice::column}) {
        auto a = votes.choose(prompt.prefix, method);
        auto expected =
            after(text, method == Voice::whole ? d.whole : d.column);
        if (a.literal != expected)
          throw std::runtime_error("Independent literal tallies disagree");
        std::cout << ',';
        show(a, votes);
      }
    }
    std::cout << ']';
  }
  void run(Span input) {
    require(!input.empty() && input.size() < label, "Invalid input length");
    Openings open;
    open.clear();
    for (Id i = 0; i < input.size(); ++i) {
      if (!input[i] || input[i] >= spellings.alphabet.size())
        throw std::out_of_range("Invalid Mass");
      open.add(input.first(i + 1), spellings);
    }
    auto answer = literal.ask(input);
    Prompt prompt{0, 0, Id(input.size()), input};
    std::cout << "{\"origins\":{";
    for (Id i = 0; i < literal::study::rules; ++i)
      std::cout << (i ? "," : "") << '"' << literal::study::names[i]
                << "\":" << answer.origins[i];
    std::cout << "},\"witnesses\":[";
    for (Id i = 0; i < answer.one.witnesses.size(); ++i)
      std::cout << (i ? "," : "") << answer.one.witnesses[i];
    std::cout << "],\"one\":";
    inspect(answer.one, prompt, open);
    std::cout << ",\"three\":";
    inspect(answer.three, prompt, open);
    std::cout << "}\n" << std::flush;
  }
};
} // namespace
int main(int argc, char **argv) try {
  if (argc != 2)
    throw std::runtime_error("Expected data folder");
  Inspect inspect(argv[1]);
  std::string line;
  while (std::getline(std::cin, line)) {
    Words ids;
    std::istringstream in(line);
    prose::Id w;
    while (in >> w)
      ids.push_back(w);
    if (!in.eof())
      throw std::runtime_error("Malformed input line");
    inspect.run(ids);
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
