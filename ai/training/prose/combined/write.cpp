// This process accepts no file containing unseen positions or outcomes.
#include "input.hpp"
#include <iostream>
namespace {
using namespace combined;
void write(const Config &config, const Path &temp) {
  File<Prior> openings(config.source.table("combined", "prior"));
  for (bool six : {false, true}) {
    Reader proposals(config, six);
    auto name = six ? "six" : "next";
    Binary answers(temp / name),
        decisions(temp / (std::string(name) + ".decisions"));
    std::array<Id, options> counts{};
    Id changes = 0;
    for (Id i = 0; i < openings.size(); ++i) {
      auto t = proposals.read(i, openings[i]);
      Id k = t.choose();
      ++counts[k];
      decisions.add(static_cast<uint8_t>(k));
      if (t.reply[k] != t.reply[plain]) {
        answers.add(Written{i, t.reply[k]});
        ++changes;
      }
    }
    proposals.check();
    answers.close();
    decisions.close();
    std::cout << name << ' ' << openings.size() << " openings, " << changes
              << " different from One\n";
    for (Id i = 0; i < options; ++i)
      if (counts[i])
        std::cout << labels[i] << ' ' << counts[i] << "\n";
  }
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 5,
          "Expected base, split, pilot flag and temporary directory");
  write(Config(argv[1], argv[2], std::string_view(argv[3]) == "pilot"),
        argv[4]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
