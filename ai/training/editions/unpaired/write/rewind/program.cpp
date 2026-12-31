// Start from an earlier visible opening. Only carry its position if
// independent writing from there reproduces the omitted part exactly.
// Other controls test the effect of retaining the opening but moving
// the alignment, or dropping words even when they were not reproduced.
#include "../paired.hpp"

struct Tail {
  Text words;
  At origin;
  int cut;

  Tail(const Result &r, int d, int dropped) : cut(dropped) {
    if (d >= int(r.continuation.size())) {
      if (r.continuation.back() != END)
        throw std::runtime_error("Unfinished short control");
      words = {END};
      origin = {-1, -1};
      return;
    }
    words = copy_part(Line(r.continuation).subspan(d));
    for (auto &move : r.taken) {
      d -= int(move.answer.proposal.words.size()) - move.seen;
      if (d < 0) {
        origin = move.origin;
        return;
      }
    }
    throw std::runtime_error("Missing proposal at the cut");
  }

  void emit(const Vocabulary &v, int k) const {
    std::cout << '\t' << cut << ',' << origin.x << ',' << origin.y;
    v.emit(words, k == 0 || k == WIDE);
  }
};

struct Rewind {
  Alignment cuts;
  PositionTable evidence;
  explicit Rewind(const Corpus &rows)
      : cuts(rows), evidence(rows, cuts.revised, Origin::Target) {}

  void answer(const Rows &row, const Vocabulary &v) const {
    Line a = row.a, b = row.b;
    const int k = int(b.size());
    const int max = std::min(k, WIDE);
    auto predict = [&](Line visible, At origin, int extra) {
      int cap = k == 0 || k == WIDE ? WIDE * int(a.size()) : WIDE + extra;
      return write(a, visible, origin, evidence, cap, Choice::Consistent,
                   Method::Reopen, true);
    };
    std::vector<Tail> tails;
    int matches = 0, near = 0, far = 0, edge = 0, inside = 0;
    for (int d = 0; d <= max; ++d) {
      Line earlier = b.first(k - d);
      auto p = observed(a, earlier, cuts.links);
      auto result = predict(earlier, p, d);
      tails.emplace_back(result, d, d);
      if (d && starts(result.continuation, b.last(d))) {
        if (tails.back().origin.x < 0)
          throw std::runtime_error("A visible Mass cannot match End");
        matches |= 1 << (d - 1);
        if (!near)
          near = d;
        far = d;
        if (tails.back().origin.y == k)
          edge = d;
        else
          inside = d;
      }
    }
    std::cout << k << '\t' << matches;
    const int one = max ? 1 : 0;
    for (int d : {0, far, near, near == 1 ? one : 0, far == max ? max : 0, edge,
                  inside, one, max})
      tails[d].emit(v, k);
    for (int d : {one, max}) {
      auto p = observed(a, b.first(k - d), cuts.links);
      Tail(predict(b, p, 0), 0, d).emit(v, k);
    }
    std::cout << '\n';
  }
};

int main(int argc, char **argv) {
  if (argc != 2)
    throw std::runtime_error("Expected a training file");
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  Vocabulary v;
  auto train = load(v, argv[1]);
  auto n = v.tokens.size();
  Rewind program(train);
  std::cout << "k\tmatches";
  for (auto label : {"ordinary", "longest", "nearest", "one", "six", "boundary",
                     "inside", "force1", "force6", "prior1", "prior6"})
    std::cout << '\t' << label << "_position\t" << label;
  std::cout << '\n';
  std::string line;
  while (std::getline(std::cin, line)) {
    program.answer(v.pair(line, false), v);
    v.forget(n);
  }
  if (!std::cin.eof() || !std::cout)
    throw std::runtime_error("Incomplete stream");
}
