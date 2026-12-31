// Independent sequential reader for the training labels used only for
// evaluation.
#include "tables.hpp"
#include "title_probe.hpp"
#include <charconv>
namespace {
using namespace audit;
Id read(const char *&current, const char *end) {
  Id x = 0;
  auto [after, error] = std::from_chars(current, end, x);
  need(error == std::errc{} && after < end && *after == '\t',
       "Missing annotation field");
  current = after + 1;
  return x;
}
void run(const Paths &p) {
  TitleProbe observe(p.output / "title.requests", p.output / "title.matches");
  Table<Id> starts(p.training() / "starts"), text(p.training() / "text"),
      pages(p.base() / "prose" / "train" / "pages");
  need(pages.size() + 1 == starts.size(), "Missing page IDs");
  std::ifstream source(p.root / "links" / "train.links.tsv");
  std::string line;
  Id previous = 0;
  Wide count = 0;
  while (std::getline(source, line)) {
    const char *current = line.data();
    auto end = current + line.size();
    Id row = read(current, end);
    if (row >= pages.size()) {
      need(p.small, "Reference outside training");
      break;
    }
    Id start = read(current, end) + starts[row],
       stop = read(current, end) + starts[row];
    Id key = read(current, end);
    need(start >= previous && start < stop && stop < starts[row + 1] && key,
         "Invalid annotation position");
    observe.add(text.view().subspan(start, stop - start), key, pages[row]);
    previous = stop;
    ++count;
  }
  need(source.eof() || p.small, "Partial read of training links");
  observe.finish();
  std::cout << count << " training labels examined\n";
}
} // namespace
int main(int argc, char **argv) try {
  run(audit::arguments(argc, argv));
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
