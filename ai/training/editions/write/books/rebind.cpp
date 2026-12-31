// All policies use the same literal placements of the supplied prefix.
#include "attach.hpp"
#include <filesystem>
#include <sstream>
#include <unordered_map>

namespace fs = std::filesystem;
struct Input {
  std::vector<std::string> names{"[Start]", "[End]"};
  std::unordered_map<std::string, Id> keys;
  Text mass(const std::string &row, bool closed) {
    std::istringstream in(row);
    std::string w;
    Text t;
    while (in >> w) {
      if (w == "[Start]" || w == "[End]")
        throw std::runtime_error("Unexpected boundary");
      auto [p, fresh] = keys.emplace(w, int(names.size()));
      if (fresh)
        names.push_back(w);
      t.push_back(p->second);
    }
    if (t.empty())
      throw std::runtime_error("Empty field");
    if (closed)
      t.push_back(END);
    return t;
  }
  Corpus read(const std::string &file, bool paired) {
    std::ifstream in(file);
    std::string line;
    Corpus data;
    while (std::getline(in, line)) {
      auto k = line.find('\t');
      if (k == std::string::npos || k != line.rfind('\t'))
        throw std::runtime_error("Expected two texts");
      data.push_back(
          {mass(line.substr(0, k), true), mass(line.substr(k + 1), paired)});
    }
    if (!in.eof() || data.empty())
      throw std::runtime_error("No requests");
    return data;
  }
};

struct Runner {
  const Input &terms;
  const Layouts &set;
  const Corpus &requests;
  fs::path folder;
  std::vector<At> initial;

  Runner(const Input &vocabulary, const Layouts &l, const Corpus &prompts,
         const std::string &directory)
      : terms(vocabulary), set(l), requests(prompts), folder(directory) {
    for (auto &q : requests)
      initial.push_back(observed(q.a, q.b, {}));
  }

  void run(const std::string &name, const Partition &cuts) const {
    PositionTable t(set.rows, cuts, Origin::Target);
    std::ofstream out(folder / (name + ".txt"));
    size_t changed = 0;
    for (size_t i = 0; i < cuts.size(); ++i)
      changed += cuts[i] != set.raw[i];
    for (size_t i = 0; i < requests.size(); ++i) {
      auto &q = requests[i];
      int cap = int(q.b.size()) == WIDE ? int(q.a.size()) * WIDE : WIDE;
      auto y = write(q.a, q.b, initial[i], t, cap, Choice::Consistent,
                     Method::Reopen, false)
                   .continuation;
      bool first = true;
      for (int w : y) {
        if (!first)
          out << ' ';
        out << terms.names.at(w);
        first = false;
      }
      out << '\n';
    }
    out.close();
    if (!out)
      throw std::runtime_error("Cannot record proposals");
    std::cout << name << '\t' << changed << '\t' << t.sites.size() << '\t'
              << requests.size() << std::endl;
  }

  void stages(const std::string &arm, const Revised &pair) const {
    run(arm + "1", pair.once);
    run(arm + "2", pair.twice);
  }
  void standard() const {
    run("raw", set.raw);
    auto both = set.all();
    run("once", both.once);
    run("twice", both.twice);
  }
  void split() const {
    for (size_t j = 0; j < schemes.size(); ++j) {
      auto [same, other] = set.split(set.groups.halves[j]);
      stages(std::string(schemes[j]) + "-same", same);
      stages(std::string(schemes[j]) + "-other", other);
    }
  }
  void books() const {
    stages("away", set.holdout(false));
    stages("size", set.holdout(true));
  }
};

int main(int argc, char **argv) {
  if (argc != 6)
    throw std::runtime_error(
        "Expected train, groups, requests, output folder and mode");
  Input v;
  auto train = v.read(argv[1], true);
  Groups groups(argv[2], int(train.size()));
  auto query = v.read(argv[3], false);
  Layouts layouts(train, groups);
  Runner session(v, layouts, query, argv[4]);
  const std::string mode = argv[5];
  if (mode == "standard" || mode == "all")
    session.standard();
  if (mode == "half" || mode == "all")
    session.split();
  if (mode == "book" || mode == "all")
    session.books();
  if (mode != "standard" && mode != "half" && mode != "book" && mode != "all")
    throw std::runtime_error("Unknown comparison");
}
