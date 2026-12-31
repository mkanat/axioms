// Input is ordered, tokenized, case-folded English. Read one request at
// a time. No path to a held-out description is given to this process.
#include "vote.hpp"
#include <charconv>
#include <iostream>
#include <unordered_map>

namespace {
using namespace descriptions;
using View = std::string_view;
class Vocabulary {
  File<char> original;
  std::unordered_map<View, Id> numbers, extra;
  std::vector<View> words;

public:
  explicit Vocabulary(const Path &index) : original(index / "words") {
    auto chars = original.view();
    View rest(chars.data(), chars.size());
    auto count = std::ranges::count(rest, '\n');
    numbers.reserve(count);
    words.reserve(count + 256);
    while (!rest.empty()) {
      auto n = rest.find('\n');
      require(n != View::npos, "Missing spelling");
      auto word = rest.substr(0, n);
      auto [_, fresh] = numbers.try_emplace(word, numbers.size());
      require(fresh, "Repeated spelling");
      words.push_back(word);
      rest.remove_prefix(n + 1);
    }
    require(!words.empty() && words[0].empty(), "End is zero");
  }
  void reset() {
    extra.clear();
    words.resize(numbers.size());
  }
  Id id(View w) {
    auto it = numbers.find(w);
    if (it != numbers.end())
      return it->second;
    auto [pos, fresh] = extra.try_emplace(w, words.size());
    if (fresh)
      words.push_back(w);
    return pos->second;
  }
  Seq tokens(View s) {
    Seq ids;
    while (!s.empty()) {
      auto n = s.find(' ');
      require(n != 0, "Empty Mass");
      ids.push_back(id(s.substr(0, n)));
      if (n == View::npos)
        break;
      s.remove_prefix(n + 1);
    }
    return ids;
  }
  void write(std::ostream &out, Span text) const {
    for (size_t i = 0; i < text.size(); ++i) {
      if (i)
        out << ' ';
      require(text[i] != 0, "Interior End");
      out << words.at(text[i]);
    }
  }
};
Id number(View &s) {
  auto n = s.find('\t');
  require(n != View::npos && n > 0, "Missing ordinal");
  Id x = 0;
  auto r = std::from_chars(s.data(), s.data() + n, x);
  require(r.ec == std::errc{} && r.ptr == s.data() + n, "Invalid ordinal");
  s.remove_prefix(n + 1);
  return x;
}
struct Outputs {
  Path folder;
  std::string split;
  bool stream, blank;
  std::map<std::string, std::ofstream> files;
  std::ofstream evidence;
  Outputs(const Path &dir, std::string name, View type, bool save)
      : folder(dir), split(std::move(name)), stream(type == "live"),
        blank(type == "blank") {
    require(stream || blank || type == "prefix",
            "Expected blank, prefix or live");
    if (save)
      open(evidence, "evidence.tsv");
  }
  void open(std::ofstream &out, const std::string &name) {
    out.exceptions(std::ios::failbit | std::ios::badbit);
    out.open(folder / (split + "." + name));
  }
  void add(const Vocabulary &vocab, Id ordinal, Id cut,
           const Answers &answers) {
    static constexpr std::array states{"end", "limit", "pass"};
    for (auto &[name, s] : answers) {
      if (!stream && !files.contains(name))
        open(files[name], name + (blank ? ".blank.tsv" : ".prefix.tsv"));
      std::ostream &out = stream ? std::cout : files.at(name);
      if (stream)
        out << name << '\t' << s.donor << '\t';
      out << ordinal << '\t' << cut << '\t' << states[Id(s.state)] << '\t';
      vocab.write(out, s.words);
      out << '\n';
    }
    if (stream)
      std::cout << std::flush;
  }
  void close() {
    for (auto &[_, file] : files)
      file.close();
    if (evidence.is_open())
      evidence.close();
  }
};
} // namespace
int main(int argc, char **argv) try {
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  require(argc == 6, "Expected index folder split mode trace-flag");
  Path root = argv[1];
  Data data(root);
  Vocabulary vocab(root);
  Writer writer(data);
  Outputs output(argv[2], argv[3], argv[4], View(argv[5]) == "1");
  Id count = 0;
  std::string line;
  while (std::getline(std::cin, line)) {
    View row = line;
    Id ordinal = number(row), k = number(row);
    auto tab = row.find('\t');
    require(tab != View::npos && row.find('\t', tab + 1) == View::npos,
            "Malformed request");
    vocab.reset();
    auto paragraph = vocab.tokens(row.substr(0, tab));
    auto prefix = vocab.tokens(row.substr(tab + 1));
    require(prefix.size() == k && (output.stream || output.blank == (k == 0)),
            "Mismatched cut");
    output.add(vocab, ordinal, k, writer.ask(paragraph, prefix));
    if (output.evidence.is_open())
      writer.trace(output.evidence, ordinal);
    if (!(++count % 10000) && !output.stream)
      std::cerr << count << " issued\n";
  }
  require(std::cin.eof(), "Unread input");
  output.close();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
