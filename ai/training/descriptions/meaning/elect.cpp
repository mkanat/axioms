#include "elect.hpp"

namespace {
using namespace roles;
void count(Path dir, Id last, Id phase, Path result) {
  require(last <= 2 && phase >= 1 && phase <= 3 && phase <= last + 1,
          "Wrong stage or pass");
  Counter counter;
  std::ofstream out(result, std::ios::binary);
  uint64_t used = 0, paired = 0, kept = 0;
  for (Id b = 0; b < buckets; ++b) {
    std::vector<Hit> marks;
    Id total = 0;
    for (Id k = 1; k <= phase; ++k) {
      total += std::filesystem::file_size(file(dir, k, b)) / sizeof(Hit);
    }
    marks.reserve(total);
    for (Id k = 1; k <= phase; ++k) {
      auto more = read<Hit>(file(dir, k, b));
      for (auto &h : more)
        if (group(h.page) <= last)
          marks.push_back(h);
    }
    std::ranges::sort(marks);
    used += marks.size();
    size_t first = 0;
    while (first < marks.size()) {
      size_t end = first + 1;
      while (end < marks.size() && marks[first].pair == marks[end].pair)
        ++end;
      ++paired;
      if (marks[first].page != marks[end - 1].page) {
        auto stat = counter.count(std::span(marks).subspan(first, end - first));
        append(out, stat);
        ++kept;
      }
      first = end;
    }
  }
  out.close();
  require(!!out, "Cannot write paired summaries");
  std::cout << used << " placements, " << paired << " different pairs, " << kept
            << " recurring\n";
}
} // namespace
int main(int argc, char **argv) try {
  using namespace roles;
  require(argc >= 2, "Need operation");
  if (std::string(argv[1]) == "count") {
    require(argc == 6, "Need folder, final article fold, pass, output");
    count(argv[2], std::stoul(argv[3]), std::stoul(argv[4]), argv[5]);
  } else {
    require(argc == 8 || argc == 9,
            "Need rule, input, output, min pages, min origins, min "
            "origins in one shape, reciprocal");
    Votes election(argv[2]);
    if (argc == 9)
      election.load(argv[8]);
    election.select(parse(argv[1]), argv[3], std::stoul(argv[4]),
                    std::stoul(argv[5]), std::stoul(argv[6]),
                    std::stoul(argv[7]));
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
