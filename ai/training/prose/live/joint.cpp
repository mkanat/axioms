// Compute all six supplementary choices from one search of each type.
// Send the literal record and the visible positions on a single line.
#include "../joint/live.hpp"
#include <iostream>
#include <sstream>
using namespace prose;
namespace {
void choose(Span text, joint_writer::Live &writer, Span prompt,
            const Literal &l) {
  require(!prompt.empty() && l.width <= prompt.size(), "Missing prefix");
  auto r = writer.rare_evidence(prompt, l.width);
  auto g = writer.gap_evidence(prompt, l.width);
  auto rare = joint_writer::apply(r, l);
  for (bool whole : {true, false}) {
    auto pref =
        whole ? joint_writer::selected_six : joint_writer::selected_next;
    auto a = rare[pref.anchored];
    auto site = gap::choose(g, l, whole)[pref.single_gap];
    auto b = site ? site + 1 : 0;
    auto result = joint_writer::combine(text, a, b, pref.order, whole);
    std::cout << a << " " << b << " " << result << " ";
  }
  std::cout << '\n' << std::flush;
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 2, "Need training base");
  Source source{argv[1], "train"};
  auto dir = source.index();
  File<Id> words(dir / "text"), counts(dir / "counts"),
      positions(dir / "positions");
  joint_writer::Live writer(words.view(), counts.view(), positions.view());
  std::string line;
  while (std::getline(std::cin, line)) {
    std::istringstream in(line);
    Literal l{};
    if (!(in >> l.width >> l.n >> l.pages >> l.whole >> l.votes >> l.column >>
          l.first_votes >> l.flags))
      throw std::runtime_error("Missing original votes");
    std::vector<Id> prefix;
    Id w;
    while (in >> w)
      prefix.push_back(w);
    require(in.eof(), "Ill-formed prefix");
    choose(words.view(), writer, prefix, l);
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
