// Compare the separately sealed 36-position completions. Search
// literal spans in both registers without crossing article boundaries.
#include "compose.hpp"
#include "seen.hpp"

namespace {
using namespace prose_pair;

bool repeated(Row row) {
  for (Id i = 1; i + six <= row.size(); ++i)
    if (contained(row.first(i + six - 1), row.subspan(i, six)))
      return true;
  return false;
}
bool tripled(Row row) {
  for (Id width = 1; width <= six; ++width)
    for (Id pos = 0; pos + width * 3 <= row.size(); ++pos)
      if (std::ranges::equal(row.subspan(pos, width * 2),
                             row.subspan(pos + width, width * 2)))
        return true;
  return false;
}

struct Survey {
  Alphabet words;
  Search index;
  std::ifstream free_text;
  std::ofstream scored;
  Survey(const std::string &prefix, const Path &training)
      : index(train(training, words)), free_text(prefix + ".free.tsv"),
        scored(prefix + ".long.tsv") {
    std::string head;
    check(bool(std::getline(free_text, head)) &&
              head == "page\tcut\tmethod\tstop\twords",
          "Invalid format");
    scored << "page\tcut\tmethod\tstop\twords\tleft\tmatch\tend_"
              "hit\tthrough\ttraining\tsource\topening\trepeat\ttriple\tauthor_"
              "training\tauthor_source\tauthor_opening\tauthor_repeat\tauthor_"
              "triple\n";
  }
  void claims(Id page, Row source, Row target_text, Id cut) {
    Row p = target_text.first(cut), goal = target_text.subspan(cut);
    auto sample = goal.first(std::min<size_t>(goal.size(), limit));
    for (Method m : free_methods) {
      std::string line;
      check(bool(std::getline(free_text, line)), "Missing free completion");
      std::istringstream f(line);
      std::string id, n, method_name, stop, text;
      check(bool(std::getline(f, id, '\t') && std::getline(f, n, '\t') &&
                 std::getline(f, method_name, '\t') &&
                 std::getline(f, stop, '\t')),
            "Truncated free completion");
      std::getline(f, text);
      check(std::stoul(id) == page && std::stoul(n) == cut &&
                method_name == names[m],
            "Order mismatch");
      auto reply = words.read(text);
      auto length = reply.size();
      check(length <= limit &&
                (stop == "end" || stop == "limit" || stop == "pass") &&
                (length == limit) == (stop == "limit"),
            "Bad stop or length");
      Id match = 0;
      while (match < std::min(length, goal.size()) &&
             reply[match] == goal[match])
        ++match;
      bool end_hit = stop == "end" && goal.size() == length;
      bool through = match == limit || (end_hit && match == length);
      scored << page << '\t' << cut << '\t' << method_name << '\t' << stop
             << '\t' << length << '\t' << goal.size() << '\t' << match << '\t'
             << end_hit << '\t' << through;
      for (auto row : {Row(reply), sample})
        scored << '\t' << (!row.empty() && index.includes(row)) << '\t'
               << (!row.empty() && contained(source, row)) << '\t'
               << (!row.empty() && contained(p, row)) << '\t' << repeated(row)
               << '\t' << tripled(row);
      scored << '\n';
    }
  }
  void run(const Path &input) {
    std::ifstream questions(input);
    Id page = pass;
    Words a, b;
    auto finish = [&]() {
      if (page != pass)
        for (Id n : {0u, 4u, 8u})
          if (n <= b.size())
            claims(page, a, b, n);
    };
    for (std::string line; std::getline(questions, line);) {
      auto [which, mass] = pair_text(line);
      if (which == "+")
        b.push_back(words.id(mass));
      else {
        finish();
        a = words.read(mass);
        b.clear();
        page = std::stoul(which);
      }
    }
    check(questions.eof() && page != pass, "Invalid questions");
    finish();
    check(free_text.peek() == EOF, "Excess free completions");
    scored.close();
    check(scored.good(), "Failed to write observations");
  }
};
} // namespace
int main(int argc, char **argv) try {
  check(argc == 4, "Expected output prefix, training text and questions");
  Survey survey(argv[1], argv[2]);
  survey.run(argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
