// Only the observations and the issued replies are mapped here.
#include "offers.hpp"
#include <iostream>
int main(int argc, char **argv) try {
  using namespace corroboration;
  require(argc == 5, "Expected root split mode destination");
  Config c(argv[1], argv[2], std::string_view(argv[3]) == "pilot");
  Path temp = argv[4];
  for (bool whole : {false, true}) {
    std::string name = whole ? "six" : "next";
    Binary out(temp / name), tags(temp / (name + ".actions"));
    std::array<Id, actions> frequencies{};
    All rows(c, whole);
    for (Id n = 0; n < rows.openings.size(); ++n) {
      Offers q = rows.next();
      auto which = q.choose();
      const auto &ans = q.answer(which);
      if (ans != q.primary.reply[plain])
        out.add(Written{n, ans});
      tags.add(uint8_t(which));
      ++frequencies[which];
    }
    out.close();
    tags.close();
    rows.check();
    for (Id i = 0; i < actions; ++i)
      if (frequencies[i])
        std::cout << name << ' ' << names[i] << ' ' << frequencies[i] << '\n';
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
