// Search the entire opposite column for both members of a proposed pair.
// Carry the uncommon-word test through the score calculation. There are no
// posting lists, candidate filters, reconstructed paths or editorial keys.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
struct Word {
  int value, uncommon, partner;
};

struct Row {
  std::vector<int> words;
  int total = 0;
};

struct Cell {
  int value = 0, left = 0, right = 0;

  // Zero records no uncommon word, a positive value one distinct spelling,
  // and -1 at least two different spellings on this side of the path.
  static int include(int seen, int word) {
    return seen == 0 || seen == word ? word : -1;
  }
};

struct Comparison {
  std::vector<Word> lex;
  std::vector<Row> left, right;
  std::vector<Cell> band;
  long long comparisons = 0;

  Comparison(int words, int m, int n) : lex(words + 1), left(m), right(n) {
    for (int i = 1; i <= words; ++i) {
      auto &[value, uncommon, partner] = lex[i];
      std::cin >> value >> uncommon >> partner;
    }
    for (auto *side : {&left, &right}) {
      for (auto &row : *side) {
        int length = 0;
        std::cin >> length;
        row.words.resize(length);
        for (auto &word : row.words) {
          std::cin >> word;
          row.total += lex.at(word).value;
        }
      }
    }
    if (!std::cin)
      throw std::runtime_error("Incomplete text");
  }

  int score(const Row &a, const Row &b) {
    ++comparisons;
    band.assign(b.words.size() + 1, Cell{});
    for (int x : a.words) {
      Cell diagonal;
      int j = 0;
      for (int y : b.words) {
        Cell previous = band[j + 1];
        // Ties prefer a match, then omission in the first text.
        Cell best = previous.value >= band[j].value ? previous : band[j];
        if (x == y || lex[x].partner == y) {
          diagonal.value += std::min(lex[x].value, lex[y].value);
          if (diagonal.value >= best.value) {
            best = diagonal;
            if (lex[x].uncommon && lex[y].uncommon) {
              best.left = Cell::include(best.left, x);
              best.right = Cell::include(best.right, y);
            }
          }
        }
        band[++j] = best;
        diagonal = previous;
      }
    }
    Cell end = band.back();
    return end.left == -1 && end.right == -1 ? end.value : 0;
  }

  int winner(bool reverse, int index) {
    const auto &query = (reverse ? right : left).at(index);
    const auto &choices = reverse ? left : right;
    int result = -1;
    int64_t top = 0, denominator = 1;
    for (int j = 0; j < int(choices.size()); ++j) {
      const auto &other = choices[j];
      int64_t value = reverse ? score(other, query) : score(query, other);
      int64_t total = query.total + other.total;
      if (!value)
        continue;
      if (value * denominator > top * total) {
        top = value;
        denominator = total;
        result = j;
      } else if (value * denominator == top * total)
        result = -1;
    }
    return result;
  }
};
} // namespace

int main() {
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  int words, m, n, stride;
  if (!(std::cin >> words >> m >> n >> stride) || words < 1 || m < 1 || n < 1 ||
      stride < 1)
    throw std::runtime_error("Missing dimensions");
  Comparison data(words, m, n);
  for (bool reverse : {false, true}) {
    for (int i = 0; i < (reverse ? n : m); i += stride) {
      auto before = data.comparisons;
      int j = data.winner(reverse, i);
      if (j >= 0 && data.winner(!reverse, j) != i)
        j = -1;
      std::cout << reverse << '\t' << i << '\t' << j << '\t'
                << data.comparisons - before << '\n';
    }
  }
}
