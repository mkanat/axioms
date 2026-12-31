// Accept only two training IDs. The choice of which scores to inspect is
// independent of the construction of the underlying position table.
#include "columns.hpp"

int main(int argc, char **argv) {
  if (argc != 5)
    throw std::runtime_error("Expected folder, window, pair list, output");
  fs::path root(argv[1]);
  auto forms = comparison(root);
  Matrix matrix(root / (std::string(argv[2]) + ".groups"), forms.size());
  Samples sample(root, forms.size());
  std::ifstream in(argv[3]);
  auto output = create(argv[4]);
  Id a, b;
  while (in >> a >> b) {
    auto score = compare(matrix, a, b);
    output << a << ' ' << b << ' ' << strict(forms[a], forms[b]) << ' '
           << disjoint(sample[a], sample[b]);
    for (auto x : score.value)
      output << ' ' << x;
    output << '\n';
  }
  if (!in.eof())
    throw std::runtime_error("Incomplete input");
  output.close();
}
