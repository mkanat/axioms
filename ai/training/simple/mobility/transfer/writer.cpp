// Arguments name a single held-out collection. There is no paired text input.
#include "choose.hpp"
using namespace movement;
int main(int argc, char **argv) try {
  require(argc == 5, "expected index, unpaired rows, edition, output");
  Path index(argv[1]);
  std::string side = argv[3];
  Sources data(index, side);
  Lexicon links(index, side == "simple");
  Rows prompts(argv[2]);
  Writer writer(data, links);
  Output out(argv[4]);
  uint64_t proposed = 0, acted = 0;
  for (Id page = 0; page < prompts.pages(); ++page) {
    auto line = prompts.row(page);
    for (Id i = 1; i <= line.size(); ++i) {
      auto receipt = writer.decide(line.first(i));
      out.add(receipt);
      proposed += receipt.link != no_word;
      acted += receipt.backed;
    }
  }
  out.close();
  std::cout << prompts.tokens() << " openings, " << proposed << " nominations, "
            << acted << " backed\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
