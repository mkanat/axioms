// Post-study intervention. Re-run the second training pass after suppressing
// one proposed word correspondence globally. Like the original, read no keys.
#include "origins.hpp"

int main(int argc, char **argv) {
  if (argc != 5 && argc != 7)
    throw std::runtime_error("Expected two training texts, the original edge "
                             "links, a result directory and an optional link");
  Text c(argv[1], argv[2]);
  Words partners(c.word.size());
  std::ifstream in(argv[3]);
  std::string x, y;
  while (in >> x >> y)
    partners[c.lookup.at(x)] = c.lookup.at(y);
  if (!in.eof())
    throw std::runtime_error("Missing links");
  if (argc == 7) {
    auto &w = partners[c.lookup.at(argv[5])];
    if (w != c.lookup.at(argv[6]))
      throw std::runtime_error("Link not originally present");
    w = 0;
  }
  const auto second = retrieve(c, partners);
  Evidence fresh(c);
  fresh.collect(second, false);
  const auto again = fresh.strongest(edge, partners);
  std::string dest = std::string(argv[4]) + "/";
  save_rows(dest + "second.rows", second);
  fresh.write(dest + "second.counts", again);
  std::ofstream f(dest + "again.words");
  for (int i = 1; i < size_of(again); i++)
    if (again[i])
      f << c.word[i] << '\t' << c.word[again[i]] << '\n';
  f.close();
  if (!f)
    throw std::runtime_error("Cannot write the revised inventory");
}
