// Reuse the writing procedures unchanged. The only training input is a
// headerless file of paired texts. Requests contain a source and a prefix.
#include "paired.hpp"

Corpus separate(const Corpus &rows, const Vocabulary &v) {
  // Make both unpaired controls independent of how the training rows
  // were linked or ordered. Retain multiplicity on each side.
  std::vector<Text> first, second;
  for (const auto &row : rows) {
    first.push_back(row.a);
    second.push_back(row.b);
  }
  auto less = [&](const Text &a, const Text &b) {
    return std::lexicographical_compare(
        a.begin(), a.end(), b.begin(), b.end(),
        [&](Id x, Id y) { return v.tokens[x] < v.tokens[y]; });
  };
  std::ranges::sort(first, less);
  std::ranges::sort(second, less);
  Corpus result;
  for (size_t k = 0; k < first.size(); ++k)
    result.push_back({std::move(first[k]), std::move(second[k])});
  return result;
}

struct Writer {
  Alignment cuts;
  PositionTable seed, final;
  Corpus unlinked;
  Substitutions loose;
  Target target;

  Writer(const Corpus &rows, const Vocabulary &v)
      : cuts(rows), seed(rows, cuts.literal, Origin::Target),
        final(rows, cuts.revised, Origin::Target), unlinked(separate(rows, v)),
        loose(unpaired(unlinked)), target(unlinked) {}

  void answer(const Rows &r, const Vocabulary &v) const {
    const Line a = r.a, b = r.b;
    const auto k = int(b.size());
    const bool complete = k == 0 || k == WIDE;
    const int cap = complete ? WIDE * int(a.size()) : WIDE;
    const At literal = observed(a, b, {});
    const At placed = observed(a, b, cuts.links);
    const int x = std::min(int(a.size()) - 1, literal.x + k - literal.y);
    auto strong = write(a, b, placed, final, cap, Choice::Consistent,
                        Method::Reopen, false);
    std::cout << k << '\t' << placed.x << '\t' << placed.y << '\t'
              << strong.first << '\t' << strong.cuts << '\t' << strong.changes;
    auto emit = [&](Line words) { v.emit(words, complete); };
    auto copy = [&](int pos) {
      auto tail = a.subspan(std::min(pos, int(a.size()) - 1));
      emit(tail.first(room(tail, cap)));
    };
    emit(strong.continuation);
    emit(write(a, b, literal, seed, cap, Choice::Consistent, Method::Reopen,
               false)
             .continuation);
    emit(
        write(a, b, placed, final, cap, Choice::Consistent, Method::Once, false)
            .continuation);
    copy(strong.first);
    copy(x);
    emit(loose.apply(a, x, cap));
    emit(target.pivot(a, b, x, cap));
    std::cout << '\n';
  }
};

int main(int argc, char **argv) {
  if (argc != 2)
    throw std::runtime_error("Expected one training file");
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  Vocabulary v;
  auto train = load(v, argv[1]);
  auto n = v.tokens.size();
  Writer program(train, v);
  std::cout << "k\torigin_a\torigin_b\tstrong_first\tstrong_steps"
               "\tstrong_changes\tstrong\tseed\tlimited\tcopy\talign\tloose"
               "\tpivot\n";
  std::string line;
  while (std::getline(std::cin, line)) {
    program.answer(v.pair(line, false), v);
    v.forget(n);
  }
  if (!std::cin.eof() || !std::cout)
    throw std::runtime_error("Incomplete stream");
}
