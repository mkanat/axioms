#include "replay.hpp"

int main(int argc, char **argv) {
  bool inspect = argc >= 6 && std::string(argv[2]) == "--inspect";
  if (argc != 2 && !(argc == 3 && std::string(argv[2]) == "--controls") &&
      !inspect)
    throw std::runtime_error(
        "Supply training [--controls | --inspect PASS A B WORD...]");
  Lexicon lex;
  std::vector<Pair> corpus;
  std::string line;
  std::ifstream file(argv[1]);
  while (std::getline(file, line))
    corpus.push_back(lex.pair(line, true));
  if (!file.eof() || corpus.empty())
    throw std::runtime_error("Missing training material");
  std::optional<Inspection> how;
  if (inspect)
    how.emplace(argc, argv, lex, corpus);
  std::array<Evidence, 3> table;
  const char *names[] = {"raw", "one", "two"};
  for (int i = 0; i < 3; ++i) {
    if (how)
      how->before(lex, i, table[i].known);
    auto learned = table[i].gather(corpus, table[std::max(0, i - 1)].known);
    if (how)
      how->after(lex, i, table[i]);
    std::cerr << names[i];
    for (int value : table[i].totals)
      std::cerr << '\t' << value;
    std::cerr << '\n';
    if (i < 2)
      table[i + 1].known = std::move(learned);
  }
  std::optional<Baselines> controls;
  if (argc == 3)
    controls.emplace(corpus, table[2]);
  std::cout << "cut\tcopied\torigin_a\torigin_b\tchosen\tsteps\tchanges"
               "\tequal\talign\tplaced\traw\tone\tsource\tsingle\tstrong"
               "\tfirst\tonce\tdirect\tcopy\tseed\tpass\torigin\ttraining"
               "\tstatic\tboth\told\tinitial\tlimited\tstrong_first"
               "\tstrong_steps\tstrong_changes\tledger\tties\tpartial\tsame";
  if (controls)
    std::cout << "\ttarget\tcolumn\tpivot\tloose\tpaired";
  std::cout << '\n';
  while (std::getline(std::cin, line)) {
    auto [a, b] = lex.pair(line, false);
    Prompt{table, a, b}.verify(lex, controls);
  }
  if (!std::cin.eof() || !std::cout)
    throw std::runtime_error("Interrupted replay");
}
