// Count prior pages containing each proposed, complete interval exactly.
// Include a page even if its short description was missing from training.
#include "../rows.hpp"
#include <sstream>

namespace {
using namespace roles;
struct Question {
  std::string words;
  std::vector<Id> phrase;
  Id pages = 0, previous = 0, anchor = 0;
};
void inspect(const Path &bank, const Path &questions, const Path &answers,
             bool pilot) {
  std::vector<Question> queries;
  std::unordered_map<std::string, Id> ids;
  std::ifstream requested(questions);
  std::string sentence, word;
  while (std::getline(requested, sentence)) {
    Question row;
    row.words = sentence;
    std::istringstream read(sentence);
    while (read >> word)
      ids.try_emplace(word, none);
    queries.push_back(row);
  }
  require(requested.eof(), "Missing phrases");
  std::ifstream names(bank / "words");
  Id n = 0;
  while (std::getline(names, word)) {
    if (auto it = ids.find(word); it != ids.end())
      it->second = n;
    ++n;
  }
  require(names.eof(), "Incomplete vocabulary");
  std::unordered_map<Id, std::vector<Question *>> by_word;
  auto earlier = read<Id>(bank / "prose_uses");
  require(earlier.size() == n, "Bad page counts");
  std::vector<uint8_t> active(n);
  for (auto &row : queries) {
    std::istringstream text(row.words);
    while (text >> word)
      row.phrase.push_back(ids.at(word));
    require(row.phrase.size() >= 3 && row.phrase.size() <= 7,
            "Invalid phrase width");
    if (std::ranges::find(row.phrase, none) != row.phrase.end())
      continue;
    // Start the equality check at the least common word.
    for (Id j = 1; j < row.phrase.size(); ++j)
      if (earlier[row.phrase[j]] < earlier[row.phrase[row.anchor]])
        row.anchor = j;
    by_word[row.phrase[row.anchor]].push_back(&row);
    active.at(row.phrase[row.anchor]) = 1;
  }
  Rows corpus(bank);
  require(corpus.letters.size() == n, "Unknown training vocabulary");
  while (corpus.next())
    if (!pilot || corpus.ordinal() % 10 != 9)
      for (Id i = 0; i < corpus.x.size(); ++i)
        if (active[corpus.x[i]])
          for (auto *q : by_word.at(corpus.x[i])) {
            auto &phrase = q->phrase;
            if (q->previous != corpus.n && i >= q->anchor &&
                i - q->anchor + phrase.size() <= corpus.x.size() &&
                std::equal(phrase.begin(), phrase.end(),
                           corpus.x.begin() + (i - q->anchor))) {
              q->previous = corpus.n;
              ++q->pages;
            }
          }
  std::ofstream save(answers);
  save << "phrase\tarticles\n";
  for (auto &q : queries)
    save << q.words << '\t' << q.pages << '\n';
  save.close();
  require(!!save, "Could not save prior exposures");
  std::cout << queries.size() << " distinct phrases, " << corpus.n
            << " earlier articles\n";
}
} // namespace
int main(int argc, char **argv) try {
  roles::require(argc == 4 || (argc == 5 && std::string(argv[4]) == "pilot"),
                 "Need corpus, phrases, destination");
  inspect(argv[1], argv[2], argv[3], argc == 5);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
