#include "motion.hpp"
#include <bit>

namespace {
using namespace signed_position;
static_assert(std::endian::native == std::endian::little);
constexpr Id steps = 6;
using Tape = std::array<std::array<Id, steps>, ways>;
static_assert(sizeof(Tape) == sizeof(Id) * steps * ways);

class Compose {
  Engine &engine;
  Row source;
  Words visible;
  Tape result;
  void continue_with(const Reply &choice, Origin o, Row open, Id depth) {
    std::map<Id, Words> branches;
    for (Id m : open) {
      Id x = result[m][depth] = choice.word[m];
      if (x != pass && x != end && depth + 1 < steps)
        branches[x].push_back(m);
    }
    for (auto &[x, options] : branches) {
      visible.push_back(x);
      auto next = o;
      next.extend(source, visible);
      continue_with(engine.answer(source, visible, next), next, options,
                    depth + 1);
      visible.pop_back();
    }
  }

public:
  Compose(Engine &writer, Row a) : engine(writer), source(a) {}
  const Tape &six(Row p, Origin o, const Reply &choice) {
    visible.assign(p.begin(), p.end());
    Words all;
    for (Id m = 0; m < ways; ++m) {
      all.push_back(m);
      result[m].fill(pass);
    }
    continue_with(choice, o, all, 0);
    return result;
  }
};

void run(Engine &engine, const Alphabet &training, const Path &questions,
         const std::string &out) {
  auto vocabulary = training;
  std::ifstream in(questions);
  std::ofstream labels_file(out + ".labels"),
      claims(out + ".directions", std::ios::binary);
  for (Id i = 0; i < ways; ++i)
    labels_file << (i ? " " : "") << labels[i];
  labels_file << '\n';
  Id page = pass, count = 0;
  Origin location;
  Words source, prompt;
  for (std::string line; std::getline(in, line);) {
    auto [which, text] = pair_text(line);
    if (which == "+") {
      check(page != pass && !text.empty(), "Missing source");
      prompt.push_back(vocabulary.id(text));
      location.extend(source, prompt);
    } else {
      page = std::stoul(which);
      source = vocabulary.read(text);
      prompt.clear();
      location = {};
    }
    auto answer = engine.answer(source, prompt, location);
    std::array<Id, 6> header{page,           Id(prompt.size()),
                             location.a,     answer.observed,
                             answer.reverse, answer.reflected};
    claims.write(reinterpret_cast<const char *>(header.data()), sizeof(header));
    Compose place(engine, source);
    auto &replies = place.six(prompt, location, answer);
    claims.write(reinterpret_cast<const char *>(replies.data()), sizeof(Tape));
    ++count;
  }
  labels_file.close();
  claims.close();
  check(in.eof() && count && claims.good() && labels_file.good(),
        "Incomplete question stream or full storage");
  vocabulary.save(out + ".words");
  std::cerr << out << " " << count << " openings\n";
}
} // namespace
int main(int argc, char **argv) try {
  check(argc >= 4 && argc % 2 == 0,
        "Expected training data and one or more (questions, prefix) pairs");
  Alphabet training;
  auto data = train(argv[1], training);
  Engine engine(data);
  for (int i = 2; i < argc; i += 2)
    run(engine, training, argv[i], argv[i + 1]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
