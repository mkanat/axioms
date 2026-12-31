// Read one whitespace-separated sequence of positive spelling IDs per line.
#include "query.hpp"
#include "selected.hpp"
#include <iostream>
#include <sstream>

namespace literal {
void ids(View v) {
  std::cout << "[";
  for (size_t i = 0; i < v.size(); ++i)
    std::cout << (i ? "," : "") << v[i];
  std::cout << "]";
}
void show(const Continuations &engine, const Evidence &e) {
  auto &c = e.record;
  std::cout << "{\"width\":" << c.width << ",\"sites\":" << c.sites
            << ",\"pages\":" << c.pages << ",\"whole_origin\":" << c.whole
            << ",\"whole\":";
  ids(engine.words(c.whole));
  std::cout << ",\"column_origin\":" << c.column << ",\"column\":";
  ids(engine.words(c.column));
  std::cout << ",\"whole_votes\":" << c.votes
            << ",\"first_votes\":" << c.first_votes << ",\"flags\":" << c.flags
            << ",\"witnesses\":";
  ids(e.witnesses);
  std::cout << "}";
}
void read(const Path &base) {
  Continuations engine(base);
  for (std::string line; std::getline(std::cin, line);) {
    std::istringstream in(line);
    std::vector<Id> visible;
    while (in >> std::ws && in.peek() != EOF) {
      Wide token;
      if (!(in >> token) || !token || token > UINT32_MAX)
        throw std::invalid_argument("Expected positive spelling IDs");
      visible.push_back(token);
    }
    auto c = engine.ask(visible);
    std::cout << "{\"one\":";
    show(engine, c.one);
    std::cout << ",\"three\":";
    show(engine, c.three);
    std::cout << ",\"next\":";
    auto next = engine.words(c.origins[study::chosen_next]);
    if (next.empty())
      std::cout << "null";
    else
      std::cout << next.front();
    std::cout << ",\"six\":";
    ids(engine.words(c.origins[study::chosen_six]));
    std::cout << "}\n" << std::flush;
  }
}
} // namespace literal

int main(int argc, char **argv) try {
  if (argc != 2)
    throw std::runtime_error("Give the root containing links and prose");
  literal::read(argv[1]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
