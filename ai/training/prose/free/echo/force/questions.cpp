// Find all candidate questions in one forward stream. The next input item
// is read only after all work on the current opening has been issued.
#include "../../../position.hpp"
#include <iostream>

namespace {
using namespace prose;

class Questions {
  Binary out;
  // Copy the end of the ring to avoid splitting a visible span across wrap.
  static constexpr Id capacity = 36;
  std::array<Id, 2 * capacity> buffer{};
  Id next{}, used{}, n{};
  Id count{};

  void ask(Span prior, Id h, Id d) {
    auto first = prior.last(h + d);
    auto second = prior.last(h);
    if (!std::ranges::equal(first.first(h), second))
      return;
    Id head = prior.size() == h + d ||
              prior[prior.size() - h - d - 1] != prior[prior.size() - h - 1];
    Id k = prior.size() - h - d;
    out.add(n);
    out.add(h);
    out.add(d);
    out.add(head);
    // Hypothesis: repeat the complete visible six. Neither the existence
    // of a next word nor the length left in the real paragraph is known.
    for (Id w : prior.subspan(k, d))
      out.add(w);
    for (Id w : first.first(6))
      out.add(w);
    ++count;
  }

public:
  explicit Questions(const Path &path) : out(path) {}

  void consume(Id x) {
    if (!x) {
      next = used = 0;
      return;
    }
    buffer[next] = buffer[next + capacity] = x;
    next = (next + 1) % capacity;
    used = std::min(used + 1, capacity);
    Span prior = Span(buffer).subspan(capacity + next - used, used);
    for (Id h : {3u, 5u})
      for (Id d = 6 - h; d <= 30 && d + h <= used; ++d)
        if (prior[used - h - d] == prior[used - h])
          ask(prior, h, d);
    ++n;
  }
  void finish() {
    require(!used, "Unterminated paragraph");
    out.close();
    std::cout << n << " openings, " << count << " candidate placements\n";
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 3, "Expected incoming text and question file");
  std::ifstream input(argv[1], std::ios::binary);
  auto read = [&](Id &x) {
    if (input.read(reinterpret_cast<char *>(&x), sizeof(x)))
      return true;
    require(input.eof() && !input.gcount(), "Failed to read an ID");
    return false;
  };
  Id x{};
  require(read(x) && !x && read(x) && !x, "Expected two leading zeros");
  Questions q(argv[2]);
  while (read(x))
    q.consume(x);
  q.finish();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
