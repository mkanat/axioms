// Verify each recorded placement from its original training witness, including
// decisions whose output is only partly visible. This does not retally votes.
#include "replay.hpp"
#include <charconv>

namespace {
using Fields = std::vector<std::string_view>;

void require(bool condition, const char *message) {
  if (!condition)
    throw std::runtime_error(message);
}

Fields pieces(std::string_view line, char split) {
  Fields result;
  while (true) {
    auto n = line.find(split);
    result.push_back(line.substr(0, n));
    if (n == line.npos)
      return result;
    line.remove_prefix(n + 1);
  }
}

int number(std::string_view s) {
  int n = 0;
  auto end = s.data() + s.size();
  auto [p, error] = std::from_chars(s.data(), end, n);
  require(error == std::errc() && p == end, "Invalid number");
  return n;
}

struct Data {
  Lexicon v;
  std::vector<Pair> rows;
  Evidence evidence;
  std::vector<const Site *> sites;

  explicit Data(const std::string &path) {
    std::string line;
    std::ifstream file(path);
    while (std::getline(file, line))
      rows.push_back(v.pair(line, true));
    require(file.eof() && !rows.empty(), "Missing training pairs");
    Partners previous;
    for (int round = 0; round < 2; ++round) {
      auto next = evidence.gather(rows, previous);
      previous = std::move(evidence.known);
      evidence = Evidence{};
      evidence.known = std::move(next);
    }
    evidence.gather(rows, previous);
    sites.resize(evidence.totals[2] - evidence.totals[4]);
    for (auto &[_, list] : evidence.by_first)
      for (auto &s : list) {
        require(!sites.at(s.id), "Repeated training index");
        sites[s.id] = &s;
      }
  }
};

struct Table {
  std::ifstream prompts, saved;
  std::map<std::string, int, std::less<>> positions;
  Data &data;
  int count = 0, steps = 0, fallback = 0, stopped = 0;
  int changes = 0, rows_changed = 0, repeat = 0, same = 0;
  int crossed = 0, cut = 0, same_visible = 0, partial_same = 0;
  int distinct_repeat = 0, later = 0, unmarked = 0;

  Table(Data &training, const std::string &requests, const std::string &ledger)
      : prompts(requests), saved(ledger), data(training) {
    std::string line;
    std::getline(saved, line);
    for (auto name : pieces(line, '\t')) {
      auto [_, unused] = positions.emplace(name, positions.size());
      require(unused, "Repeated column name");
    }
    require(prompts && saved, "Missing prompts or results");
  }

  void verify(View a, Text b, const Fields &values) {
    require(values.size() == positions.size(), "Uneven row");
    auto field = [&](const char *name) {
      return values.at(positions.at(name));
    };
    int q = int(b.size()), first = number(field("strong_first"));
    int cap = !q || q == span ? span * int(a.size()) : span;
    require(q == number(field("cut")), "Wrong opening");
    auto anchor = last_origin(a, b, data.evidence.known);
    require(anchor ==
                Point{number(field("origin_a")), number(field("origin_b"))},
            "Wrong final origin");
    auto copied = a.substr(first, cap);
    require(data.v.show(copied) == field("copy"), "Wrong source continuation");
    int cursor = first, moved = 0, changed = 0, distinct = 0;
    Text limited;
    auto out = [&] { return View(b).substr(q); };
    for (auto record : pieces(field("ledger"), ' ')) {
      auto list = pieces(record, ',');
      require(list.size() == 9, "Broken step");
      std::array<int, 9> numbers;
      std::ranges::transform(list, numbers.begin(), number);
      auto [x, y, seen, w, h, id, votes, total, place] = numbers;
      require(x == cursor && x >= anchor.first && y >= anchor.second &&
                  y + seen == int(b.size()) && (!moved || !seen) && 0 <= seen &&
                  seen < h && h <= span && w > 0 && w <= span &&
                  x + w <= int(a.size()),
              "Broken placement");
      auto left = a.substr(x, w);
      View right;
      if (id == -1) {
        require(!seen && w == 1 && h == 1 && !votes && !total && !place,
                "Invalid fallback");
        ++fallback;
        right = left;
      } else {
        auto &s = *data.sites.at(id);
        require(s.z.n == w && s.z.m == h && s.a.substr(s.z.a, w) == left,
                "Wrong witness or source");
        require(votes >= 2 && votes <= total && place >= 1 &&
                    depth(s, a, b, x, y, target) >= place,
                "Ineligible witness");
        right = s.b.substr(s.z.b, h);
      }
      require(right.substr(0, seen) == View(b).substr(y), "Contradicts prefix");
      int room = cap - int(out().size());
      require(room > 0, "Step after limit");
      auto exposed = right.substr(seen, room);
      if (left != right) {
        ++changed;
        crossed += seen != 0;
        cut += seen + room < h;
        bool agrees = exposed == a.substr(x, exposed.size());
        same_visible += agrees;
        partial_same += agrees && (seen || seen + room < h);
        distinct += !agrees;
      }
      b += exposed;
      cursor += w;
      ++moved;
      auto finish_now = [&] {
        Text tail(out());
        tail += a.substr(cursor, cap - tail.size());
        return tail;
      };
      if (moved == 1)
        require(data.v.show(finish_now()) == field("initial"), "First control");
      if (changed && limited.empty())
        limited = finish_now();
    }
    require(moved == number(field("strong_steps")) &&
                changed == number(field("strong_changes")),
            "Wrong step counts");
    require(!out().empty() && data.v.show(out()) == field("strong"),
            "Witness text does not reconstruct forecast");
    require(data.v.show(limited.empty() ? out() : View(limited)) ==
                field("limited"),
            "First change control");
    bool ends = out().back() == finish;
    require(std::ranges::count(out(), finish) == int(ends) &&
                (ends ? cursor == int(a.size()) : int(out().size()) == cap),
            "Misplaced End");
    ++count;
    steps += moved;
    changes += changed;
    stopped += ends;
    rows_changed += changed > 0;
    repeat += changed > 1;
    same += changed && copied == out();
    distinct_repeat += distinct > 1;
    later += changed > 1 && limited != out();
    unmarked += !changed && copied != out();
  }

  void run() {
    std::string prompt, predictions;
    while (std::getline(prompts, prompt)) {
      require(bool(std::getline(saved, predictions)), "Missing ledger row");
      auto [a, b] = data.v.pair(prompt, false);
      try {
        verify(a, std::move(b), pieces(predictions, '\t'));
      } catch (const std::exception &e) {
        std::cerr << "Failed at request " << count << " with " << e.what()
                  << '\n';
        throw;
      }
    }
    require(count && prompts.eof() && !std::getline(saved, predictions) &&
                saved.eof(),
            "Unmatched ledger rows");
    std::cout << count << ' ' << steps << ' ' << fallback << ' ' << stopped
              << ' ' << changes << ' ' << crossed << ' ' << cut << ' '
              << same_visible << ' ' << partial_same << ' ' << rows_changed
              << ' ' << repeat << ' ' << same << ' ' << distinct_repeat << ' '
              << later << ' ' << unmarked << '\n';
  }
};
} // namespace

int main(int argc, char **argv) try {
  if (argc < 4 || argc % 2)
    throw std::runtime_error(
        "Expected training and one or more request/ledger pairs");
  Data data(argv[1]);
  for (int i = 2; i < argc; i += 2)
    Table(data, argv[i], argv[i + 1]).run();
} catch (const std::exception &e) {
  std::cerr << "Cannot verify ledger. " << e.what() << '\n';
  return 1;
}
