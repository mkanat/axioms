// This process has access only to the requests and projected training rows.
// An optional argument provides two sorted alternatives for a separate task.
#include "choose.hpp"
#include <iostream>
namespace orders {

Rivals alternatives(const Vocabulary &v, std::istream &input) {
  std::string line;
  require(bool(std::getline(input, line)), "Missing rivals");
  auto split = line.find('\t');
  require(split != line.npos, "Expected two alternatives");
  auto read_order = [&](View source) {
    Sequence row;
    words(source, [&](View s) {
      auto code = v.code(s);
      require(code && row.size() < maximum, "Invalid alternative");
      row.push_back(code);
    });
    return full(row);
  };
  return {read_order(View(line).substr(0, split)),
          read_order(View(line).substr(split + 1))};
}

void publish(std::ostream &out, const Response &response) {
  out << response.choices;
  auto list = [&](const std::vector<Id> &ranks) {
    out << '\t';
    if (ranks.empty())
      out << '-';
    else if (ranks.size() == response.choices)
      out << '*';
    else
      for (Id i = 0; i < ranks.size(); ++i) {
        if (i)
          out << ',';
        out << ranks[i];
      }
  };
  list(response.observed);
  for (auto &w : response.winners)
    list(w.ranks);
  out << '\n';
}
int run(int argc, char **argv) {
  require(argc >= 5,
          "Provide requests, output, rivals or dash, and teaching file(s)");
  Vocabulary vocab(argv[1]);
  auto requests = vocab.requests(argv[1]);
  Tables training;
  for (auto &row : requests)
    training.request(row.tokens);
  size_t seen = 0;
  for (int i = 4; i < argc; ++i)
    seen += training.learn(vocab, argv[i]);
  std::cerr << requests.size() << " requests, " << training.bags.size()
            << " bags, " << seen << " training rows\n";
  std::optional<std::ifstream> contrast;
  if (View(argv[3]) != "-")
    contrast = read(argv[3]);
  std::ofstream output(argv[2]);
  require(output.good(), "Cannot write output");
  output << "count\tobserved";
  for (auto name : names)
    output << '\t' << name;
  output << '\n';
  uint64_t considered = 0;
  for (auto &r : requests) {
    std::optional<Rivals> options;
    if (contrast)
      options = alternatives(vocab, *contrast);
    auto response = Reader(training, r).write(options);
    publish(output, response);
    considered += response.choices;
  }
  if (contrast) {
    std::string extra;
    require(!std::getline(*contrast, extra) && contrast->eof(), "Extra rivals");
  }
  output.close();
  require(output.good(), "Incomplete output");
  std::cerr << considered << " possible orders\n";
  return 0;
}
} // namespace orders

int main(int argc, char **argv) {
  try {
    return orders::run(argc, argv);
  } catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
  }
}
