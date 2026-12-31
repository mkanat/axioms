// Write from the supplied prefix only. Realign on generated text, including
// after mistakes. The adjacent-request scoring script is never used here.
#include "replay.hpp"

namespace {
enum class Mode { Once, Each, Units, Back, Recover };
using Training = std::array<Evidence, 3>;

struct Live {
  const Training &evidence;
  const Text &a, &opening;
  // Share a lookup only when the supplied and generated texts are identical.
  std::map<Text, Path> decisions{};

  const Path &placed(const Text &b) {
    auto [p, fresh] = decisions.try_emplace(b);
    if (fresh) {
      Prompt request{evidence, a, b};
      request.cap = span;
      p->second =
          request.trace(last_origin(a, b, evidence[2].known), 2, strong);
    }
    return p->second;
  }

  Text produce(Mode mode, int cap) {
    Text b = opening;
    while (true) {
      auto &current = placed(b);
      auto first = b.size();
      std::istringstream log(current.ledger);
      std::string step;
      bool restart = false;
      while (std::getline(log, step, ' ')) {
        std::ranges::replace(step, ',', ' ');
        std::istringstream data(step);
        int x, y, seen, take, height;
        if (!(data >> x >> y >> seen >> take >> height) ||
            y + seen != int(b.size()) || seen >= height)
          throw std::runtime_error("Invalid next placement");
        int wrote = int(b.size() - opening.size());
        bool single = mode == Mode::Each || (mode == Mode::Once && !wrote);
        int quantity = std::min(cap - wrote, single ? 1 : height - seen);
        b += current.output.substr(b.size() - first, quantity);
        wrote += quantity;
        if (wrote == cap || b.back() == finish)
          return b.substr(opening.size());
        bool consider =
            mode == Mode::Recover || (mode == Mode::Back && wrote == 1);
        if (single || mode == Mode::Units ||
            (consider && placed(b).x < x + take)) {
          restart = true;
          break;
        }
      }
      if (!restart)
        throw std::runtime_error("Interrupted output");
    }
  }

  void show(const Lexicon &v, bool whole) {
    std::cout << v.show(placed(opening).output);
    for (auto f :
         {Mode::Once, Mode::Each, Mode::Units, Mode::Back, Mode::Recover})
      std::cout << '\t' << v.show(produce(f, span));
    if (whole)
      for (auto f : {Mode::Each, Mode::Units})
        std::cout << '\t' << v.show(produce(f, span * int(a.size())));
    std::cout << '\n';
  }
};
} // namespace

int main(int argc, char **argv) try {
  bool whole = argc == 3 && std::string_view(argv[2]) == "--whole";
  if (argc != 2 && !whole)
    throw std::runtime_error("Expected a training file and optionally --whole");
  Lexicon v;
  std::vector<Pair> rows;
  std::ifstream file(argv[1]);
  std::string line;
  while (std::getline(file, line))
    rows.push_back(v.pair(line, true));
  if (!file.eof() || rows.empty())
    throw std::runtime_error("Missing training material");
  Training evidence;
  for (int i = 0; i <= 2; ++i) {
    auto known = evidence[i].gather(rows, evidence[std::max(0, i - 1)].known);
    if (i < 2)
      evidence[i + 1].known = std::move(known);
  }
  std::cout << "normal\tonce\teach\tunits\tback\trecover";
  if (whole)
    std::cout << "\teach_full\tunits_full";
  std::cout << '\n';
  while (std::getline(std::cin, line)) {
    auto [a, b] = v.pair(line, false);
    Live{evidence, a, b}.show(v, whole);
  }
  if (!std::cin.eof() || !std::cout)
    throw std::runtime_error("Interrupted request stream");
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
