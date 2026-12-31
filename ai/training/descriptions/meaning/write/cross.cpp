#include "cross.hpp"
int main(int argc, char **argv) try {
  using namespace cross;
  require(argc == 6,
          "Need training, examples, requests, output and ratio bound");
  Path dest = argv[4];
  std::filesystem::create_directories(dest);
  Reader r(argv[1], argv[3]);
  Catalogue library(argv[2], r.words.names.size(), std::stoul(argv[5]));
  Sites sites(library);
  std::array<std::ofstream, total> pages;
  std::array<std::ofstream, branches> alternatives;
  std::array<Id, total> active{};
  for (Id i = 0; i < total; ++i)
    pages[i].open(dest / (std::string(labels[i]) + ".tsv"));
  for (Id i = 1; i < branches; ++i)
    alternatives[i].open(dest / (std::string(method[i]) + ".tsv"));
  std::ofstream trace(dest / "cross.trace");
  trace << "page\tcut\tx\ty\ti\tp\tq\tdonor\tdonors\tother_x\tother_y\tagree"
           "\tboth\ttotal\tvotes\ttie\tnew\tmarks\n";
  uint64_t seen = 0, over_limit = 0, over_intervention = 0;
  while (r.next()) {
    Selected choices(r, library, sites);
    seen += choices.visited;
    over_limit += choices.over_limit;
    for (Id i = 0; i < total; ++i) {
      const auto &n = choices.winners[i];
      if (n.supplied()) {
        auto &answer = n.reply.leading.chosen;
        r.answer(pages[i], Cells(answer).first(length(answer)));
        ++active[i];
      } else
        r.pass(pages[i]);
    }
    const auto &n = choices.winners[changed];
    for (Id i = 1; i < branches; ++i)
      if (!n.supplied())
        r.pass(alternatives[i]);
      else {
        auto answer = variant(Treatment(i), r, n);
        // Do not modify any part of a Collection already begun by the
        // writer of the prefix. A changed width also changes subsequent sites.
        over_intervention += !answer[0];
        if (!answer[0] || ((i == other || i == literal || i == stationary) &&
                           r.known.size() > n.reply.leading.first->q))
          answer = n.reply.leading.chosen;
        r.answer(alternatives[i], Cells(answer).first(length(answer)));
      }
    if (n.supplied()) {
      auto &a = n.entry->role;
      auto &s = n.reply.leading;
      auto &e = *s.first;
      r.begin(trace);
      trace << r.words.show(a.x) << '\t' << r.words.show(a.y) << '\t' << n.start
            << '\t' << e.p << '\t' << e.q << '\t' << e.page << '\t'
            << n.candidate->donors.size() << '\t' << r.words.show(e.role.x)
            << '\t' << r.words.show(e.role.y) << '\t' << n.reply.quality.first
            << '\t' << n.reply.quality.second << '\t' << n.reply.total << '\t'
            << s.votes << '\t' << n.reply.tied << '\t';
      uint32_t unknown = 0;
      for (Id j = 0; j < length(s.chosen); ++j)
        unknown |= uint32_t(s.chosen[j] >= r.learned) << j;
      trace << unknown << '\t';
      for (Id j = 0; j < length(s.chosen); ++j) {
        if (j)
          trace << ' ';
        if (j < e.q)
          trace << int(e.marks[j]);
        else if (j < e.q + width(a.y))
          trace << 0;
        else
          trace << int(e.marks[j - width(a.y) + width(e.role.y)]);
      }
      trace << '\n';
    }
  }
  trace.close();
  require(!!trace, "Could not finish diagnostics");
  std::cout << r.seen << " requests, " << seen << " external contacts\n";
  std::cout << over_limit << " overlength changes, " << over_intervention
            << " overlength interventions\n";
  for (Id i = 0; i < total; ++i) {
    pages[i].close();
    require(!!pages[i], "Could not save answer");
    std::cout << labels[i] << " wrote " << active[i] << '\n';
  }
  for (Id i = 1; i < branches; ++i) {
    alternatives[i].close();
    require(!!alternatives[i], "Could not save change");
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
