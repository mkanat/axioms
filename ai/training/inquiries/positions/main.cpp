// A long-lived process. Training examples precede a single E line. Each
// later question supplies just two rows plus optional positional contacts.
#include "write.hpp"
#include <iostream>

namespace {
using namespace positions;

void expect(bool condition, const char *why) {
  if (!condition)
    throw std::runtime_error(why);
}

Row read_row() {
  int n{};
  std::cin >> n;
  expect(std::cin && n >= 0 && n <= 1'000'000, "Invalid input width");
  Row row(n);
  for (auto &w : row) {
    std::cin >> w.original >> w.folded >> w.form;
    expect(std::cin && w.original && w.folded && w.form && w.form < start,
           "Invalid spelling");
  }
  return row;
}

Training prepare() {
  Examples data;
  char cmd = 0;
  while (std::cin >> cmd && cmd == 'T') {
    Row p = read_row(), q = read_row(), a = read_row();
    std::string order;
    std::cin >> order;
    expect(bool(std::cin), "Missing question and answer key");
    data[std::move(p)].push_back(
        {std::move(q), std::move(a), std::move(order)});
  }
  expect(cmd == 'E', "Missing end of training");
  return Training(data);
}

void summary(const Training &t) {
  auto a = t.audit;
  std::cout << "{\"examples\":" << a.examples << ",\"passages\":" << a.passages
            << ",\"sites\":" << a.sites << ",\"missing\":" << a.missing
            << ",\"repeated\":" << a.repeated << ",\"rotated\":" << a.changed
            << ",\"groups\":" << t.tables.size()
            << ",\"forms\":" << t.exposure.size() << "}" << std::endl;
}

void report(const Training &t, Ballot &b, const Row &p, int limit,
            bool controls, bool trace) {
  auto list = b.rank(p, limit);
  std::cout << "[" << b.k << "," << count(t.groups, b.head) << ","
            << b.best[Combined].sites << ",[";
  bool comma = false;
  for (auto &x : list) {
    if (comma)
      std::cout << ',';
    comma = true;
    std::cout << '[' << x.span.i << ',' << x.span.j << ',' << x.weight.level
              << ',' << x.voted << ',' << x.form.n << ',' << x.form.d << ','
              << int(x.flanks) << ']';
  }
  std::cout << "],{";
  if (controls)
    for (size_t k = 0; k < Methods; ++k) {
      if (k)
        std::cout << ',';
      Span s = b.best[k].span;
      std::cout << '"' << labels[k] << "\":[" << s.i << ',' << s.j << ']';
    }
  std::cout << "},[";
  comma = false;
  if (trace && !list.empty()) {
    auto s = list.front().span;
    for (auto [q, pword] : b.positions.matches) {
      int d = Positions::displacement(s, pword);
      if (!d || d < -radius || d > radius)
        continue;
      const auto &v = b.positions.table[q][radius + d];
      if (comma)
        std::cout << ',';
      comma = true;
      std::cout << '[' << q << ',' << pword << ',' << d << ',' << v[Left] << ','
                << v[Right] << ']';
    }
  }
  std::cout << "]]" << std::endl;
}

void issue(const Training &t, char cmd) {
  expect(cmd == 'R' || cmd == 'A' || cmd == 'V', "Unknown request");
  int limit;
  std::cin >> limit;
  expect(std::cin && limit > 0, "Invalid number of answers");
  Row p = read_row(), q = read_row();
  int n;
  std::cin >> n;
  expect(std::cin && n >= 0 && n <= 1'000'000, "Invalid number of contacts");
  std::vector<std::pair<int, int>> extra(n);
  for (auto &[a, b] : extra)
    std::cin >> a >> b;
  expect(bool(std::cin), "Missing additional contacts");
  Ballot b(t, p, q, extra);
  if (cmd == 'R')
    b.elect<false>(t, p);
  else
    b.elect<true>(t, p);
  report(t, b, p, limit, cmd != 'R', cmd == 'V');
}
} // namespace

int main() {
  std::ios_base::sync_with_stdio(false);
  std::cin.tie(nullptr);
  try {
    Training t = prepare();
    summary(t);
    char cmd;
    while (std::cin >> cmd)
      issue(t, cmd);
  } catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
  }
}
