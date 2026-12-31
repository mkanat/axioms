// Supply only changed replies in the shared seven-integer exchange format.
#include "selected.hpp"
#include <iostream>

namespace literal::study {
using check::Words;

Words after(View text, Id origin) {
  Words out{};
  if (!origin)
    out.fill(UINT32_MAX);
  else
    for (auto &x : out)
      if (!(x = text[++origin]))
        break;
  return out;
}

struct Exchange {
  std::ofstream out;
  Id different = 0, first = 0;
  explicit Exchange(const Path &file) : out(file, std::ios::binary) {
    out.exceptions(std::ios::badbit | std::ios::failbit);
  }
  void offer(Id i, View words, Id base, Id selected) {
    if (base == selected)
      return;
    auto a = after(words, base), b = after(words, selected);
    if (a == b)
      return;
    ++different;
    first += a[0] != b[0];
    out.write(reinterpret_cast<const char *>(&i), sizeof(i));
    out.write(reinterpret_cast<const char *>(b.data()), sizeof(b));
  }
  void close(Rule prior, Rule rule) {
    out.close();
    std::cout << names[rule] << " from " << names[prior] << ", " << different
              << " changed replies, " << first << " changed first positions\n";
  }
};

void run(const Path &base, const std::string &split, const Path &dest) {
  Path dir = base / "prose" / "literal";
  Map<Id> train(base / "links" / "index" / "text");
  Map<Reply> a(dir / (split + ".one")), b(dir / (split + ".three"));
  Map<Extra> counts(dir / (split + ".extra"));
  Map<ties::Both> ties(dir / (split + ".ties"));
  if (a.n != b.n || a.n != counts.n || a.n != ties.n)
    throw std::runtime_error("Different decision sets");
  Exchange next(dest / "strong_next"), six(dest / "strong_six");
  for (Id i = 0; i < a.n; ++i) {
    auto c = select(a.base[i], b.base[i], counts.base[i], ties.base[i]);
    next.offer(i, train.data(), c[one_col], c[chosen_next]);
    six.offer(i, train.data(), c[one], c[chosen_six]);
  }
  next.close(one_col, chosen_next);
  six.close(one, chosen_six);
}
} // namespace literal::study

int main(int argc, char **argv) try {
  if (argc != 4)
    throw std::runtime_error("Expected base, split and output directory");
  literal::study::run(argv[1], argv[2], argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
