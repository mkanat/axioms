// Supply a fresh opening made entirely from the writer's own first six
// positions. Compare moving back to the old source origin with finding
// another origin for the same words. Only Start requests are accepted.
#include "../paired.hpp"

struct Resume {
  Alignment cuts;
  PositionTable positions;

  explicit Resume(const Corpus &rows)
      : cuts(rows), positions(rows, cuts.revised, Origin::Target) {}

  Result generate(Line a, Line b, At from) const {
    auto out = write(a, b, from, positions, WIDE * int(a.size()),
                     Choice::Consistent, Method::Reopen, true);
    if (out.continuation.back() != END || out.taken.empty())
      throw std::runtime_error("Missing final proposal");
    return out;
  }

  // A visible fragment keeps all votes for the original winning exchange.
  // A different answer from exactly the same coordinates must therefore
  // start from a deeper column match that was previously tied.
  void check_revote(Line a, Line b, const Move &old) const {
    const auto point = old.origin;
    if (point.y >= WIDE || !old.answer.valid())
      throw std::runtime_error("Changed answer at preserved boundary");
    auto changed = positions.decide(a, b, point, Choice::Consistent);
    if (!changed.valid() || changed.depth <= old.answer.depth ||
        changed.proposal == old.answer.proposal)
      throw std::runtime_error("New answer without a deeper match");
    const auto pattern = columns(a, b, point, Origin::Target);
    PositionTable::Bounds range{0, int(positions.records.size())};
    for (int d = 0; d < changed.depth; ++d)
      range = positions.restrict_to(range, d, pattern[d]);
    Tallies before;
    for (int i = range.first; i < range.second; ++i) {
      const auto site = positions.records[i].site;
      const auto &pair = positions.rows[site.row];
      if (starts(a.subspan(point.x), site.z.left(pair.a)))
        before.enter(site.number,
                     {site.z.width(), copy_part(site.z.right(pair.b))});
    }
    auto top = before.best(changed.depth, Choice::Frequent);
    if (!top.tied || top.n < changed.n)
      throw std::runtime_error("No prior tie at the new depth");
  }

  // Keep a partial Collection intact. If it contains End, finish it.
  // Otherwise realign on the whole enlarged opening once and continue.
  Text delay(Line a, Line issued, int boundary, const Text &reset) const {
    if (boundary == WIDE)
      return reset;
    Text out = copy_part(issued.subspan(WIDE, boundary - WIDE));
    if (out.back() == END)
      return out;
    auto b = issued.first(boundary);
    auto tail = generate(a, b, observed(a, b, cuts.links));
    out.insert(out.end(), tail.continuation.begin(), tail.continuation.end());
    return out;
  }

  void answer(const Rows &r, const Vocabulary &v) const {
    if (!r.b.empty())
      throw std::runtime_error("Expected empty target opening");
    const Line a = r.a;
    auto initial = generate(a, {}, {0, 0});
    const Line issued = initial.continuation;
    if (issued.size() <= WIDE) {
      std::cout << "-1\t-1\t-1\t-1\t-1\t-1\t-1\t-1\t-1\t-1";
      v.emit(issued, true);
      std::cout << "\t\t\t\t\t\t\n";
      return;
    }

    const auto m = std::ranges::find_if(initial.taken, [](const Move &step) {
      return step.origin.y + int(step.answer.proposal.words.size()) > WIDE;
    });
    if (m == initial.taken.end() || m->origin.y > WIDE)
      throw std::runtime_error("Missing crossing or next proposal");
    const auto point = m->origin;
    const auto &offer = m->answer.proposal;
    auto b = issued.first(WIDE);
    const At redo = observed(a, b, cuts.links);
    auto reset = generate(a, b, redo);
    auto pinned = generate(a, b, point);
    auto literal = generate(a, b, observed(a, b, {}));
    const auto first = reset.taken.front().origin;
    const auto other = literal.taken.front().origin;
    if (!std::ranges::equal(issued.subspan(WIDE), pinned.continuation))
      check_revote(a, b, *m);
    if (point == first && pinned.continuation != reset.continuation)
      throw std::runtime_error("Different responses from identical origins");
    const int size = int(offer.words.size());
    auto delayed = delay(a, issued, point.y < WIDE ? point.y + size : WIDE,
                         reset.continuation);
    std::cout << point.x << '\t' << point.y << '\t' << offer.take << '\t'
              << size << '\t' << first.x << '\t' << first.y << '\t' << other.x
              << '\t' << other.y << '\t' << redo.x << '\t' << redo.y;
    v.emit(issued, true);
    v.emit(reset.continuation, true);
    v.emit(pinned.continuation, true);
    v.emit(literal.continuation, true);
    v.emit(delayed, true);

    // Interfere with alignment alone. Keep every actual vote on the
    // original source. Both masked positions lie outside the six forward
    // source columns starting at the uninterrupted origin.
    if (redo.x - 1 >= point.x + WIDE && redo.y > 0 &&
        redo.x + 1 < int(a.size()) && a[redo.x - 1] == b[redo.y - 1]) {
      for (int x : {redo.x - 1, redo.x}) {
        auto hidden = copy_part(a);
        hidden[x] = int(v.tokens.size());
        At placed = observed(hidden, b, cuts.links);
        v.emit(generate(a, b, placed).continuation, true);
      }
    } else {
      std::cout << "\t\t";
    }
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
  Resume program(train);
  std::cout << "base_x\tbase_y\ttake\tlength\treset_x\treset_y\tliteral_x"
               "\tliteral_y\tanchor_x\tanchor_y\tfull\treset\tpinned\tliteral"
               "\tdelay\thide\tneighbor\n";
  std::string line;
  while (std::getline(std::cin, line)) {
    program.answer(v.pair(line, false), v);
    v.forget(n);
  }
  if (!std::cin.eof() || !std::cout)
    throw std::runtime_error("Incomplete stream");
}
