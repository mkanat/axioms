// Input is two independent lists of unlabelled passages, in any order.
// Only this command generates the hypothetical word correspondences.
#include "origins.hpp"

int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error(
        "Expected two training texts and an output directory");
  Text c(argv[1], argv[2]);
  std::string out = std::string(argv[3]) + "/";
  auto save = [&](const std::string &name, const Words &other) {
    std::ofstream f(out + name + ".words");
    int count = 0;
    for (int x = 1; x < size_of(other); x++)
      if (other[x]) {
        f << c.word[x] << '\t' << c.word[other[x]] << '\n';
        count++;
      }
    if (!f)
      throw std::runtime_error("Missing link file");
    std::cout << name << ' ' << count << '\n';
  };

  Words empty(c.word.size());
  Pairs first = retrieve(c, empty);
  std::cout << "rows " << c.a.size() << ' ' << c.b.size() << '\n';
  std::cout << "first " << first.size() << '\n';
  save_rows(out + "first.rows", first);
  Evidence e(c);
  e.collect(first, true);
  e.collect_flanks();
  Words partners = e.strongest(edge);
  save("flank", e.strongest(flank));
  save("topic", e.strongest(topic));
  save("gap", e.strongest(gap));
  save("edge", partners);
  save("opposite", e.strongest(opposite));
  save("equal", e.strongest(equal));
  save("point", e.strongest(point));
  save("rotate", rotate(c, partners));
  e.write(out + "first.counts", partners);

  // Merely forbidding used endpoints can itself reveal new alignments.
  save("unused", e.strongest(edge, partners));
  for (auto &r : first)
    r.anchors = align(c.a[r.s], c.b[r.t], c.weight, partners);
  Evidence moved(c);
  moved.collect(first, false);
  save("divide", moved.strongest(edge, partners));

  auto second = retrieve(c, partners);
  std::cout << "second " << second.size() << '\n';
  save_rows(out + "second.rows", second);
  Evidence fresh(c);
  fresh.collect(second, false);
  Words again = fresh.strongest(edge, partners);
  save("again", again);
  fresh.write(out + "second.counts", again);
  auto third = retrieve(c, again);
  std::cout << "third " << third.size() << '\n';
  save_rows(out + "third.rows", third);
  Evidence last(c);
  last.collect(third, false);
  save("third", last.strongest(edge, again));
}
