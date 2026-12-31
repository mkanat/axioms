// For every token that might distinguish two Collections, record its
// nearest earlier use in this paragraph if there was one. Previous links
// can be followed repeatedly to enumerate all such uses.
#include "shared.hpp"
#include <iostream>

using namespace returns;
int main(int argc, char **argv) try {
  require(argc == 2, "Expected base folder");
  Source source{argv[1], "train"};
  Text train(source.index());
  Spellings spell(source);
  std::vector<Id> last(spell.rare.size());
  Path dest = output(source);
  Binary bits(dest / "bits"), offset(dest / "offset"),
      previous(dest / "earlier");
  auto words = train.words.view();
  Id first = 2, now = 0, active = 0;
  for (Id a = 0; a < words.size(); a += 64) {
    Wide mask = 0;
    offset.add(now);
    Id upper = std::min<size_t>(a + 64, words.size());
    for (Id q = a; q < upper; ++q) {
      Id w = words[q];
      if (!w) {
        first = q + 1;
        continue;
      }
      if (!spell.special(w))
        continue;
      ++active;
      if (last[w] >= first) {
        mask |= Wide(1) << (q - a);
        previous.add(last[w]);
        ++now;
      }
      last[w] = q;
    }
    bits.add(mask);
  }
  offset.add(now);
  bits.close();
  offset.close();
  previous.close();
  std::cout << train.tokens() << " tokens, " << active << " distinctive, "
            << now << " repeated\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
