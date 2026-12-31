// Which occurrences support the chosen first column? What was known about
// the current book's hitherto unseen-in-training spellings at this opening?
#include "answers.hpp"
using namespace books;

namespace {
enum Source { None, EarlierOnly, PrefixOnly, Both, Sources };
enum Group {
  SupportAll,
  SupportWord,
  JointTarget,
  JointOffer,
  ReturnTarget,
  ReturnOffer,
  Groups
};
constexpr std::array<const char *, Sources> sources{"none", "earlier", "prefix",
                                                    "both"};
constexpr std::array<const char *, Groups> groups{
    "support",     "word_support",  "joint_target",
    "joint_offer", "return_target", "return_offer"};
constexpr std::array<const char *, 7> widths{"0", "1", "2", "3",
                                             "4", "5", "6+"};
constexpr std::array<const char *, 4> relations{"no_train", "shorter", "equal",
                                                "longer"};
constexpr std::array<const char *, 3> previous{"0", "1", "2+"};

struct Count {
  Id n = 0, before = 0, after = 0, different = 0, win = 0, loss = 0;
  void add(Id a, Id b, Id target) {
    ++n;
    before += a == target;
    after += b == target;
    different += a != b;
    win += a != b && b == target;
    loss += a != b && a == target;
  }
};

Source where(Support range, Id start) {
  if (!range.first)
    return None;
  if (range.first >= start)
    return PrefixOnly;
  return range.last < start ? EarlierOnly : Both;
}

struct Word {
  Support range;
  Id n = 0;
  void observe(Id p) {
    if (!n++)
      range.first = p;
    range.last = p;
  }
};

struct Report {
  std::unordered_map<Id, Word> book;
  Count counts[Groups][Sources][widths.size()][relations.size()]{};
  void add(Id p, Id start, Id target, const Answers &a, Reply local, Reply t,
           Reply one, Support backing, const Input &in, Id known) {
    auto novel = [&](Id w) {
      return w != missing && w >= known && in.letters[w];
    };
    if (novel(in.text[p]))
      book[in.text[p]].observe(p);
    bool active = applies(local, t);
    Id w = active ? std::min(local.width, horizon) : 0;
    if (active) {
      Id r = !t.width                 ? 0
             : local.width < t.width  ? 1
             : local.width == t.width ? 2
                                      : 3;
      Source s = where(backing, start);
      require(s != None && backing.last <= p &&
                  in.text[backing.first + 1] == a[JointCol][0] &&
                  in.text[backing.last + 1] == a[JointCol][0],
              "Incorrect first-column witnesses");
      counts[SupportAll][s][w][r].add(a[fallback_col][0], a[JointCol][0],
                                      target);
      if (in.letters[target])
        counts[SupportWord][s][w][r].add(a[fallback_col][0], a[JointCol][0],
                                         target);
    } else {
      require(a[JointCol] == a[fallback_col], "Incorrect column fallback");
    }
    auto check = [&](Group author, Group offer, Id width, Method baseline,
                     Method method) {
      Id y = a[method][0], b = a[baseline][0];
      if (novel(target)) {
        const Word &d = book[target];
        require(b != target && (d.n || target != y),
                "Wrote an unknown first occurrence");
        counts[author][where(d.range, start)][width][std::min(d.n, 2u)].add(
            b, y, target);
      }
      if (novel(y)) {
        const Word &d = book[y];
        require(d.n && (method != ReturnCol || d.range.last >= start),
                "No visible source for unknown word");
        counts[offer][where(d.range, start)][width][std::min(d.n, 2u)].add(
            b, y, target);
      }
    };
    check(JointTarget, JointOffer, w, fallback_col, JointCol);
    check(ReturnTarget, ReturnOffer, std::min(one.width, horizon), OneCol,
          ReturnCol);
  }

  void emit(std::ostream &out, Id book_id) const {
    for (Id g = 0; g < Groups; ++g)
      for (Id s = 0; s < Sources; ++s)
        for (Id w = 0; w < widths.size(); ++w)
          for (Id r = 0; r < relations.size(); ++r) {
            auto d = counts[g][s][w][r];
            if (d.n)
              out << book_id << '\t' << groups[g] << '\t' << sources[s] << '\t'
                  << widths[w] << '\t'
                  << (g <= SupportWord ? relations[r] : previous.at(r)) << '\t'
                  << d.n << '\t' << d.before << '\t' << d.after << '\t'
                  << d.different << '\t' << d.win << '\t' << d.loss << '\n';
          }
  }
};

void run(const Files &f) {
  Input in(f);
  File<Reply> one(f.table("literal", "one")),
      three(f.table("literal", "three")), joint(f.source("j"));
  File<Recent> recent(f.source("recent"));
  File<Answers> sealed(f.source("answers"));
  Id known = std::filesystem::file_size(f.index() / "counts") / sizeof(Id) - 1;
  std::ofstream out(f.path("origins.tsv"));
  out.exceptions(std::ios::badbit | std::ios::failbit);
  out << "book\tgroup\tsource\twidth\tevidence\tn\tbefore\tafter\tchanged\twin"
         "\tloss\n";
  for (Id first = 0, r; first < in.rows(); first = r) {
    Report result;
    for (r = first; r < in.rows() && in.pages[r] == in.pages[first]; ++r)
      for (Id p = in.first(r); p < in.stop(r); ++p) {
        Id i = p - r - 2;
        result.add(p, in.first(r), in.text[p + 1], sealed[i], joint[i],
                   three_pages ? three[i] : one[i], one[i], recent[i].backing,
                   in, known);
      }
    result.emit(out, in.pages[first]);
  }
  out.close();
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected base split scratch destination");
  run(Files(argv[1], argv[2], argv[3], argv[4]));
} catch (const std::exception &error) {
  std::cerr << error.what() << '\n';
  return 1;
}
