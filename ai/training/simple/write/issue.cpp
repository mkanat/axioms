// The query file supplies one visible token per request. There is no
// declaration of the target length. No scoring or reference file is read.
#include "compose.hpp"
#include <bit>
namespace {
using namespace prose_pair;
static_assert(std::endian::native == std::endian::little);
constexpr auto title = "page\tcut\tmethod\tstop\twords\n";
void bounds(std::ofstream &out) {
  out.exceptions(std::ios::badbit | std::ios::failbit);
}
void binary(std::ofstream &out, Row r) {
  out.write(reinterpret_cast<const char *>(r.data()), r.size_bytes());
}
void report(std::ostream &out, Id page, Id cut, Row a, const Thoughts &t) {
  auto p = t.skip.two;
  if (!p.ok())
    return;
  auto &e = *p.evidence;
  out << page << '\t' << cut << '\t' << t.origin.a << '\t' << p.pos << '\t'
      << e.most << '\t' << e.yes << '\t' << e.seen << '\t' << e.widths.size()
      << '\t' << int(e.novel(a[p.pos])) << '\n';
}
void trace(std::ofstream &out, const Thoughts &t) {
  auto &o = t.origin;
  auto &v = t.target_vote;
  auto &g = t.skip.joined;
  std::array<Id, 10> compact{
      o.a,     o.b,         o.width,          v.width,
      v.top.n, v.top.total, v.top.first.page, v.top.first.b,
      g.pos,   g.shape};
  binary(out, compact);
  for (auto d : {t.bridge.all, t.bridge.three}) {
    std::array<Id, 9> votes{
        d.columns,      d.marked.value,      d.marked.n,
        d.marked.total, d.marked.first.page, d.marked.first.b,
        d.action_word,  d.literal.value,     d.literal.n};
    binary(out, votes);
  }
  for (auto &u : t.lexicon.all) {
    std::array<Id, 6> row{u.support,   u.left,  u.written,
                          u.at_source, u.round, u.reply};
    binary(out, row);
  }
}
void run(const Path &input, const Path &output, Writer &writer, Alphabet &abc,
         bool long_run) {
  std::ifstream data(input);
  check(data.good(), "Missing question stream");
  auto file = [&](const char *extension) {
    return output.string() + extension;
  };
  std::ofstream single(file(".point"), std::ios::binary),
      several(file(".six"), std::ios::binary),
      trace_file(file(".trace"), std::ios::binary), land(file(".land.tsv")),
      free(file(".free.tsv")), summary(file(".labels"));
  for (auto f : {&single, &several, &trace_file, &land, &free, &summary})
    bounds(*f);
  free << title;
  land << "page\tcut\tu\td\tfixed\tpassed\tseen\twidths\tnovel\n";
  for (Id i = 0; i < methods; ++i)
    summary << (i ? " " : "") << names[i];
  summary << '\n';
  for (Method m : real_methods)
    summary << (m == copy ? "" : " ") << names[m];
  summary << '\n';
  Id page = pass, n = 0;
  Origin o;
  Words a, p;
  for (std::string line; std::getline(data, line);) {
    auto [which, value] = pair_text(line);
    if (which == "+") {
      check(page != pass && !value.empty() && value.find(' ') == value.npos,
            "Bad visible Mass");
      p.push_back(abc.id(value));
      o.extend(a, p);
    } else {
      page = std::stoul(which);
      a = abc.read(value);
      check(!a.empty(), "Empty source");
      p.clear();
      o = {};
    }
    auto t = writer.think(a, p, o);
    auto answer = writer.answer(a, p, t);
    std::array<Id, 2> header{page, Id(p.size())};
    binary(single, header);
    binary(single, answer.word);
    report(land, page, p.size(), a, t);
    trace(trace_file, t);
    bool extended = p.empty() || p.size() == 4 || p.size() == 8;
    if (long_run || extended) {
      Composer generate(writer, a);
      auto results = generate.expand(p, o, answer, t, long_run, extended);
      if (long_run)
        for (auto m : real_methods)
          binary(several, Row(results[m]).first(six));
      if (extended)
        free_output(free, abc, page, p.size(), results);
    }
    if (++n % 50000 == 0)
      std::cerr << n << " requests\n";
  }
  check(data.eof() && n, "No openings written");
  abc.save(file(".words"));
  for (auto f : {&single, &several, &trace_file, &land, &free, &summary})
    f->close();
  std::cerr << n << " requests written\n";
}
void live(Writer &writer, Alphabet &abc) {
  std::cout << title << std::flush;
  Id i = 0;
  for (std::string line; std::getline(std::cin, line);) {
    auto [s, t] = pair_text(line);
    auto a = abc.read(s), p = abc.read(t);
    check(!a.empty(), "Empty ordinary source");
    auto o = align(a, p);
    auto thoughts = writer.think(a, p, o);
    auto reply = writer.answer(a, p, thoughts);
    Composer write(writer, a);
    free_output(std::cout, abc, i++, p.size(),
                write.expand(p, o, reply, thoughts, false, true));
    std::cout << std::flush;
  }
}
} // namespace
int main(int argc, char **argv) try {
  check(argc == 6 || argc == 8,
        "Expected train, exchanges, base rule, final rule, mode and optional "
        "questions and destination");
  Alphabet abc;
  auto data = train(argv[1], abc);
  Writer writer(data, abc, argv[2], {method(argv[3]), method(argv[4])});
  if (argc == 6) {
    check(std::string_view(argv[5]) == "live", "Missing question stream");
    live(writer, abc);
  } else {
    std::string_view mode = argv[5];
    check(mode == "all" || mode == "brief", "Expected all or brief");
    run(argv[6], argv[7], writer, abc, mode == "all");
  }
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
