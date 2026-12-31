// Keep one representative for each whole description, with its multiplicity.
// Token IDs are an arbitrary fixed ordering. Two rows are the same only when
// every position from the beginning through the final zero agrees.
#include "../../prose/position.hpp"
#include <iostream>
#include <vector>

using namespace prose;

int main(int argc, char **argv) try {
  require(argc == 3, "Expected index and count destination");
  const Text rows(argv[1]);
  auto text = rows.words.view();
  std::vector<Id> ordered;
  ordered.reserve(rows.rows());
  for (Id i = 0; i < rows.rows(); ++i) {
    auto p = rows.starts[i], z = rows.starts[i + 1];
    require(p < z && z <= text.size() && !text[z - 1],
            "Unterminated description");
    if (text[p])
      ordered.push_back(p);
  }
  auto compare = [&](Id p, Id q) {
    while (text[p] && text[p] == text[q]) {
      ++p;
      ++q;
    }
    return text[p] <=> text[q];
  };
  std::ranges::sort(ordered, [&](Id a, Id b) {
    auto v = compare(a, b);
    return v == 0 ? a < b : v < 0;
  });
  Binary output(argv[2]), class_id(Path(argv[1]) / "class");
  std::vector<Id> by_site(text.size());
  Id distinct = 0;
  for (Id i = 0, last = 0; i < ordered.size(); i = last) {
    last = i + 1;
    while (last < ordered.size() && compare(ordered[i], ordered[last]) == 0)
      ++last;
    if (i)
      require(compare(ordered[i - 1], ordered[i]) < 0,
              "Disordered descriptions");
    for (Id j = i; j < last; ++j)
      by_site[ordered[j]] = ordered[i];
    output.add(ordered[i]);
    output.add(last - i);
    ++distinct;
  }
  for (Id i = 0; i < rows.rows(); ++i)
    class_id.add(by_site[rows.starts[i]]);
  class_id.close();
  output.close();
  std::cout << ordered.size() << " descriptions and " << distinct
            << " distinct\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
