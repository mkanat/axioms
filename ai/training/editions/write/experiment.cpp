#include "words.hpp"
#include <fstream>
#include <sstream>
#include <string>
#include <unordered_map>

struct Words {
  std::vector<std::string> entries{"[Start]", "[End]"};
  std::unordered_map<std::string, Id> ids;

  Text encode(const std::string &raw, bool closed) {
    std::istringstream input(raw);
    std::string token;
    Text result;
    while (input >> token) {
      if (token == "[Start]" || token == "[End]")
        throw std::runtime_error("Invalid token");
      auto [p, fresh] = ids.emplace(token, int(entries.size()));
      if (fresh)
        entries.push_back(token);
      result.push_back(p->second);
    }
    if (result.empty() && closed)
      throw std::runtime_error("Expected nonempty English text");
    if (closed)
      result.push_back(END);
    return result;
  }

  Rows parse(const std::string &raw, bool complete) {
    auto i = raw.find('\t');
    if (i == std::string::npos || raw.find('\t', i + 1) != std::string::npos)
      throw std::runtime_error("Expected two fields");
    return {encode(raw.substr(0, i), true),
            encode(raw.substr(i + 1), complete)};
  }

  std::string render(Line line) const {
    std::string buffer;
    for (Id w : line) {
      if (!buffer.empty())
        buffer += " ";
      buffer += entries.at(w);
    }
    return buffer;
  }
};

Corpus load(Words &w, const std::string &file) {
  std::ifstream input(file);
  std::string s;
  Corpus rows;
  while (std::getline(input, s))
    rows.push_back(w.parse(s, true));
  if (!input.eof() || rows.empty())
    throw std::runtime_error("No paired training rows");
  return rows;
}

Text copy_suffix(Line a, int x, int cap) {
  auto tail = a.subspan(std::min(x, int(a.size()) - 1));
  return copy_part(tail.first(room(tail, cap)));
}

struct Training {
  Exchanges one, two;
  Partition raw, once, twice;
  const Corpus &rows;

  explicit Training(const Corpus &c) : rows(c) {
    raw = divide_all(c, {});
    one = learn(c, raw, {});
    once = divide_all(c, one);
    two = learn(c, once, one);
    twice = divide_all(c, two);
    report("raw", raw, {});
    report("one", once, one);
    report("two", twice, two);
  }

  void report(const char *label, const Partition &table,
              const Exchanges &set) const {
    int n = 0, identical_n = 0, long_n = 0;
    int consumed = 0, copied = 0, long_tokens = 0;
    for (int r = 0; r < int(table.size()); ++r) {
      const auto &cuts = table[r];
      for (int j = 1; j < int(cuts.size()); ++j) {
        Segment z{cuts[j - 1], cuts[j]};
        ++n;
        consumed += z.width();
        if (std::ranges::equal(z.left(rows[r].a), z.right(rows[r].b))) {
          ++identical_n;
          copied += z.width();
        }
        if (z.width() > WIDE || z.height() > WIDE) {
          ++long_n;
          long_tokens += z.width();
        }
      }
    }
    std::cerr << label << "\t" << set.size << "\t" << set.additional << "\t"
              << n << "\t" << identical_n << "\t" << long_n << "\t" << consumed
              << "\t" << copied << "\t" << long_tokens << "\n";
  }
};

void explain(const Words &w, Line a, const PositionTable &table,
             const Result &r) {
  std::cerr << "Proposed " << w.render(r.continuation) << '\n';
  for (auto &m : r.taken) {
    if (!m.changed)
      continue;
    auto &v = m.answer;
    auto &s = table.sites.at(v.witness);
    auto &old = table.rows.at(s.row);
    std::cerr << "At " << m.origin.x << " " << m.origin.y << " exchange "
              << w.render(a.subspan(m.origin.x, v.proposal.take)) << " for "
              << w.render(v.proposal.words) << ", visible " << m.seen
              << ", votes " << v.n << "/" << v.sites << " depth " << v.depth
              << " tied " << v.tied << "\n";
    std::cerr << "Witness " << s.row << " at " << s.z.first.x << " and "
              << s.z.first.y << "\n"
              << w.render(old.a) << "\n"
              << w.render(old.b) << "\n";
  }
}

struct Writers {
  Training t;
  PositionTable raw, once, twice, source, joint;
  Substitutions loose, paired;
  Target other;
  explicit Writers(const Corpus &train)
      : t(train), raw(train, t.raw, Origin::Target),
        once(train, t.once, Origin::Target),
        twice(train, t.twice, Origin::Target),
        source(train, t.twice, Origin::Source),
        joint(train, t.twice, Origin::Joint), loose(unpaired(train)),
        paired(paired_words(train, t.twice)), other(train) {}

  void write_all(const Words &w, const Rows &request, int cap,
                 bool trace) const {
    Line a = request.a, b = request.b;
    auto literal = observed(a, b, {});
    auto middle = observed(a, b, t.one);
    auto final = observed(a, b, t.two);
    auto k = int(b.size());
    auto x = std::min(int(a.size()) - 1, literal.x + k - literal.y);
    auto direct =
        write(a, b, final, twice, cap, Choice::Frequent, Method::Reopen, false);
    auto strong = write(a, b, final, twice, cap, Choice::Consistent,
                        Method::Reopen, true);
    std::cout << k << '\t' << x << '\t' << final.x << '\t' << final.y << '\t'
              << direct.first << '\t' << direct.cuts << '\t' << direct.changes;
    auto emit = [&](const Text &y) { std::cout << '\t' << w.render(y); };
    auto forecast = [&](At pos, const PositionTable &which, Choice rule,
                        Method mode) {
      emit(write(a, b, pos, which, cap, rule, mode, false).continuation);
    };
    emit(copy_suffix(a, k, cap));
    emit(copy_suffix(a, x, cap));
    emit(other.literal(b, cap));
    emit(other.pivot(a, b, x, cap));
    emit(copy_suffix(a, direct.first, cap));
    forecast(literal, raw, Choice::Frequent, Method::Reopen);
    forecast(middle, once, Choice::Frequent, Method::Reopen);
    forecast(final, source, Choice::Frequent, Method::Reopen);
    forecast(final, twice, Choice::Single, Method::Reopen);
    emit(strong.continuation);
    forecast(final, twice, Choice::Frequent, Method::First);
    forecast(final, twice, Choice::Frequent, Method::Once);
    emit(direct.continuation);
    emit(other.literal(b, cap, 1));
    emit(loose.apply(a, x, cap));
    emit(paired.apply(a, strong.first, cap));
    emit(copy_suffix(a, strong.first, cap));
    forecast(literal, raw, Choice::Consistent, Method::Reopen);
    forecast(middle, once, Choice::Consistent, Method::Reopen);
    forecast(final, raw, Choice::Consistent, Method::Reopen);
    forecast(literal, twice, Choice::Consistent, Method::Reopen);
    forecast(final, source, Choice::Consistent, Method::Reopen);
    forecast(final, joint, Choice::Consistent, Method::Reopen);
    emit(write(a, b, final, twice, cap, Choice::Consistent, Method::Reopen,
               false, &source)
             .continuation);
    forecast(final, twice, Choice::Consistent, Method::First);
    forecast(final, twice, Choice::Consistent, Method::Once);
    std::cout << '\t' << strong.first << '\t' << strong.cuts << '\t'
              << strong.changes << '\t';
    bool first_entry = true;
    for (auto &m : strong.taken) {
      auto &v = m.answer;
      if (!first_entry)
        std::cout << ' ';
      first_entry = false;
      std::cout << m.origin.x << ',' << m.origin.y << ',' << m.seen << ','
                << v.proposal.take << ',' << v.proposal.words.size() << ','
                << v.witness << ',' << v.n << ',' << v.sites << ',' << v.depth;
    }
    std::cout << '\n';
    if (trace)
      explain(w, a, twice, strong);
  }
};

int main(int argc, char **argv) {
  if (argc < 2 || argc > 3)
    throw std::runtime_error("Expected training file and optional mode");
  const bool trace = argc > 2 && std::string(argv[2]) == "trace";
  Words w;
  auto train = load(w, argv[1]);
  Writers group(train);
  std::string s;
  std::cout << "cut\tcopied\torigin_a\torigin_b\tchosen\tsteps\tchanges"
               "\tequal\talign\ttarget\tpivot\tplaced\traw\tone\tsource"
               "\tsingle\tstrong\tfirst\tonce\tdirect"
               "\tcolumn\tloose\tpaired\tcopy\tseed\tpass\torigin\ttraining"
               "\tstatic\tboth\told\tinitial\tlimited"
               "\tstrong_first\tstrong_steps\tstrong_changes\tledger\n";
  while (std::getline(std::cin, s)) {
    auto request = w.parse(s, false);
    int cap = trace || request.b.empty() || request.b.size() == WIDE
                  ? int(request.a.size()) * WIDE
                  : WIDE;
    group.write_all(w, request, cap, trace);
  }
  if (!std::cin.eof() || !std::cout)
    throw std::runtime_error("Incomplete input or output");
}
