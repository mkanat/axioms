// An independent check of every new placement, matching literal sequences
// from their least frequent folded member across the whole article corpus.
#include "../source.hpp"

struct Query {
  std::array<Id, 5> words;
  Id size, pivot, first = UINT32_MAX;
};

int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error("Expected articles and proposals");
  fs::path root(argv[2]), queries(argv[3]);
  auto rows = boundaries(argv[1]);
  auto fold = load<Id>(queries / "folds");
  auto counts = load<Frequency>(root / "counts");
  if (fold.size() != counts.size())
    throw std::runtime_error("Missing fold IDs");
  Text freq(1 + *std::max_element(fold.begin(), fold.end()));
  for (Id w = 1; w < counts.size(); w++)
    freq[fold[w]] += counts[w].tokens;
  std::vector<Text> by_pivot(freq.size());
  std::vector<Query> requests;
  std::ifstream in(queries / "sequences");
  Query query{};
  while (in >> query.size) {
    if (query.size < 2 || query.size > 5)
      throw std::runtime_error("Invalid request width");
    query.pivot = 0;
    for (Id i = 0; i < query.size; i++) {
      auto &w = query.words[i];
      if (!(in >> w) || !fold.at(w))
        throw std::runtime_error("Invalid request word");
      if (freq[fold[w]] < freq[fold[query.words[query.pivot]]])
        query.pivot = i;
    }
    by_pivot[fold[query.words[query.pivot]]].push_back(requests.size());
    requests.push_back(query);
  }
  if (!in.eof())
    throw std::runtime_error("Incomplete request");
  scan(root, rows, [&](Id, Id row, Id, Line words) {
    for (Id i = 0; i < words.size(); i++) {
      for (Id j : by_pivot[fold[words[i]]]) {
        auto &q = requests[j];
        if (i < q.pivot || i - q.pivot + q.size > words.size())
          continue;
        bool exact = true;
        Id k = 0;
        while (k < q.size) {
          Id actual = words[i - q.pivot + k];
          if (fold[actual] != fold[q.words[k]])
            break;
          exact &= actual == q.words[k];
          k++;
        }
        if (k == q.size) {
          if (exact)
            throw std::runtime_error("Proposed continuation already observed");
          q.first = std::min(q.first, row);
        }
      }
    }
  });
  auto out = create(queries / "variants");
  for (auto &q : requests)
    out << q.first << '\n';
  out.close();
}
