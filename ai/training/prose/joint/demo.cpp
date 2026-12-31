// Inspect each return in a tiny user-supplied training collection using the
// same saved decision functions as the full transfer and repeated-origin tests.
#include "recur/reader.hpp"
#include "repeat/collect.hpp"
#include <iostream>
#include <sstream>

namespace {
using namespace reapply;
void emit(Reply reply) {
  for (auto w : reply)
    std::cout << ' ' << w;
}

void ask(Reader &reader, linked_positions::Search &search,
         std::vector<Id> prompt, Span starts, Span articles) {
  auto page = [&](Id p) {
    return articles[std::upper_bound(starts.begin(), starts.end(), p) -
                    starts.begin() - 1];
  };
  auto v = reader.ask(prompt);
  std::cout << v.one.width << ' ' << v.one.n << ' ' << v.gap.length << ' '
            << v.gap.n;
  emit(v.choices[one_whole]);
  emit(v.choices[gap_whole]);
  auto &m = v.marked.whole;
  if (m && m->accepted()) {
    auto &reply = v.choices[move_whole];
    Id through = std::countr_zero(m->mask) + 1;
    require(through <= horizon && reply[through - 1] == m->x,
            "Lost the first transferred Mass");
    std::cout << ' ' << m->x << ' ' << m->y << ' ' << m->d << ' ' << through
              << ' ' << m->place.count;
    emit(reply);
    prompt.insert(prompt.end(), reply.begin(), reply.begin() + through);
    auto next = reader.ask(prompt);
    auto last = search.last(prompt, next.one.width);
    auto found = search.count(prompt, next.one.width, page);
    auto &bound = found.candidates[linked_positions::bound];
    std::cout << ' ' << next.one.width << ' ' << last.length << ' ' << last.n
              << ' ' << found.length << ' ' << found.repeats << ' ' << bound.n;
    emit(next.choices[move_whole]);
    emit(after(reader.words(), last.whole));
    emit(after(reader.words(), bound.whole));
  }
  std::cout << '\n';
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 2, "Provide a training directory");
  Path base(argv[1]);
  Reader reader(base);
  File<Id> starts(base / "links" / "index" / "starts"),
      articles(base / "prose" / "train" / "pages");
  linked_positions::Search search(reader.words(), reader.counts(),
                                  reader.positions());
  std::string line;
  while (std::getline(std::cin, line)) {
    std::istringstream in(line);
    std::vector<Id> prompt;
    Id w;
    while (in >> w)
      prompt.push_back(w);
    require(in.eof(), "Expected word numbers");
    ask(reader, search, std::move(prompt), starts.view(), articles.view());
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
