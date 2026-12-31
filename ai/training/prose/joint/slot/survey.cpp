// Only the prefix, saved donor choice and training counts are used here.
#include "../gap/match.hpp"
#include <iostream>

int main(int argc, char **argv) try {
  using namespace prose;
  require(argc == 4, "Expected base split ballots");
  Source source{argv[1], argv[2]};
  File<gap::Answer> ballots(argv[3]);
  Text held(source.target());
  File<Id> text(source.index() / "text"), offsets(source.index() / "counts");
  constexpr std::array<Id, 8> cap{256,  1024,  2048,  4096,
                                  8192, 16384, 32768, 65536};
  struct Panel {
    uint64_t eligible = 0, nx = 0, ny = 0;
  };
  std::array<std::array<Panel, 8>, cap.size()> panels{};
  auto count = [&](Id x) {
    return x + 1 < offsets.size() ? offsets[x + 1] - offsets[x] : 0;
  };
  Id row = 0, disagreements = 0, any = 0;
  for (auto &entry : ballots.view()) {
    auto &a = entry.choices[gap::joint];
    if (a.empty())
      continue;
    ++any;
    while (held.starts[row + 1] - row - 3 <= entry.request)
      ++row;
    Id opening = entry.request + row + 3, p = a.column + 1;
    Id d = 1;
    while (d <= a.length && held.words[opening - d] == text[p - d])
      ++d;
    require(d >= 2 && d < a.length, "Missing mismatch");
    Id x = held.words[opening - d], y = text[p - d], z = text[p];
    if (!z || x == z || y == z)
      continue;
    ++disagreements;
    Id nx = count(x), ny = count(y);
    if (!nx)
      continue;
    for (size_t j = 0; j < cap.size(); j++) {
      if (std::max(nx, ny) > cap[j])
        continue;
      auto &r = panels[j][std::min<Id>(d, 7)];
      ++r.eligible;
      r.nx += nx;
      r.ny += ny;
    }
  }
  std::cout << "Preserving last\t" << any << "\tDistinct with real last\t"
            << disagreements << '\n';
  std::cout << "limit\tdistance\teligible\tx_sites\ty_sites\n";
  for (size_t j = 0; j < cap.size(); j++)
    for (Id d = 2; d <= 7; d++) {
      auto &r = panels[j][d];
      std::cout << cap[j] << '\t' << d << '\t' << r.eligible << '\t' << r.nx
                << '\t' << r.ny << '\n';
    }
} catch (std::exception &err) {
  std::cerr << err.what() << '\n';
  return 1;
}
