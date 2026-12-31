// Read short pairs and print every optimized update for direct checking.
#include "effect.hpp"

int main() {
  using namespace probe;
  Id m, n;
  while (std::cin >> m >> n) {
    std::vector<Id> x(m), y(n);
    for (auto &a : x)
      std::cin >> a;
    for (auto &b : y)
      std::cin >> b;
    Id gap = std::max(m, n) - std::min(m, n);
    auto out = Overlays(x).compare(0, 0, y, gap);
    auto &s = out.base;
    std::cout << s.M << ' ' << s.S << ' ' << s.F << ' ' << s.R << ' ' << s.V
              << ' ' << s.A << ' ' << s.B;
    for (auto flag : out.delta) {
      std::cout << ' ' << Id(flag);
      for (auto &rank : s.without(flag))
        for (Id v : rank)
          std::cout << ' ' << v;
    }
    std::cout << '\n';
  }
}
