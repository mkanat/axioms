// Compare the custom-prompt interface against independent batch artifacts.
#include "query.hpp"
#include <iostream>

namespace literal {
void replay(const Path &base) {
  auto out = base / "prose" / "literal", target = base / "prose" / "dev";
  Map<Reply> one(out / "dev.one"), three(out / "dev.three");
  Map<Id> wa(out / "dev.one.witnesses"), wb(out / "dev.three.witnesses");
  Map<check::Extra> extra(out / "dev.extra");
  Map<ties::Both> tied(out / "dev.ties");
  Map<Id> text(target / "text"), starts(target / "starts");
  Continuations engine(base);
  if (engine.ask({}).origins != study::Choices{})
    throw std::runtime_error("Empty prompt");
  bool bad = false;
  try {
    engine.ask(std::array<Id, 3>{1, 0, 1});
  } catch (const std::invalid_argument &) {
    bad = true;
  }
  if (!bad)
    throw std::runtime_error("Accepted an interior End");
  Wide a = 0, b = 0;
  Id i = 0;
  auto inspect = [](const Evidence &e, const Reply &c, View witnesses,
                    Wide &offset) {
    if (std::memcmp(&e.record, &c, sizeof(c)) ||
        !std::ranges::equal(
            e.witnesses, witnesses.subspan(offset, c.compact() ? c.sites : 0)))
      throw std::runtime_error("Custom evidence disagrees");
    offset += e.witnesses.size();
  };
  for (Id r = 0; r + 1 < starts.n; ++r) {
    Id begin = starts.base[r];
    for (Id j = begin + 1; j < starts.base[r + 1]; ++j, ++i) {
      auto c = engine.ask(text.data().subspan(begin, j - begin));
      inspect(c.one, one.base[i], wa.data(), a);
      inspect(c.three, three.base[i], wb.data(), b);
      auto expected = study::select(one.base[i], three.base[i], extra.base[i],
                                    tied.base[i]);
      if (c.origins != expected)
        throw std::runtime_error("Custom controls disagree");
      for (Id p : c.origins) {
        auto words = engine.words(p);
        if (words.empty() != (p == 0) || words.size() > horizon ||
            (!words.empty() && words.size() < horizon && words.back()))
          throw std::runtime_error("Bad termination");
      }
    }
  }
  if (i != one.n || i != three.n || i != extra.n || i != tied.n || a != wa.n ||
      b != wb.n)
    throw std::runtime_error("Extra batch records");
  std::cerr << i << " prefixes match all evidence and " << study::rules
            << " literal controls\n";
}
} // namespace literal

int main(int argc, char **argv) try {
  if (argc != 2)
    throw std::runtime_error("Give the pilot root");
  literal::replay(argv[1]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
