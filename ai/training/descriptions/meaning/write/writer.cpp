#include "select.hpp"
int main(int argc, char **argv) try {
  using namespace describe;
  require(argc == 6,
          "Need training, examples, requests, output and ratio bound");
  Path dest = argv[4];
  std::filesystem::create_directories(dest);
  Reader r(argv[1], argv[3]);
  Catalogue library(argv[2], r.words.names.size(), std::stoul(argv[5]));
  Opportunities audit(library);
  std::array<Sheet, count> sheets;
  for (Id i = 0; i < count; ++i)
    sheets[i].open(dest, Rule(i), i <= main_rule || i == unaltered);
  uint64_t volume = 0;
  while (r.next()) {
    Answers trial(library, r, audit);
    volume += trial.available;
    for (Id i = 0; i < count; ++i)
      sheets[i].write(r, trial.choices[i], Rule(i));
  }
  audit.finish(dest, r);
  std::cout << r.seen << " requests, " << volume << " example readings\n";
  for (Id i = 0; i < count; ++i) {
    sheets[i].finish();
    std::cout << titles[i] << " wrote " << sheets[i].accepted << '\n';
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
