// Replay every recorded origin, then compare its continuation with the held-out
// row.
#include "choose.hpp"
using namespace movement;

namespace {
struct Hit {
  Reply text{};
  Id next = 0, exact = 0, six = 0, real = 0, count = 0;
  Hit(Reply answer, Reply asked) : text(answer) {
    next = text.front() == asked.front();
    exact = text == asked;
    six = exact && asked.back();
    for (Id i = 0; i < limit && text[i] == asked[i]; ++i) {
      ++count;
      if (!text[i])
        break;
      ++real;
    }
  }
};
using Outcomes = std::vector<Hit>;
struct Count {
  Id answered = 0, changed = 0, moves = 0, next = 0, gain = 0, loss = 0,
     exact = 0, exact_gain = 0, exact_loss = 0, six = 0, six_gain = 0,
     six_loss = 0, stop = 0, premature = 0, real = 0, count = 0, pages = 0,
     helped = 0, hurt = 0;
  int delta = 0;
  bool acted = false;
  void add(const Hit &a, const Hit &b, const Reply &ref) {
    answered += a.text.front() != no_word;
    changed += a.text.front() != b.text.front();
    moves += a.text != b.text;
    next += a.next;
    gain += a.next > b.next;
    loss += a.next < b.next;
    exact += a.exact;
    exact_gain += a.exact > b.exact;
    exact_loss += a.exact < b.exact;
    six += a.six;
    six_gain += a.six > b.six;
    six_loss += a.six < b.six;
    stop += !a.text.front();
    premature += !a.text.front() && ref.front();
    real += a.real;
    count += a.count;
    delta += int(a.next) - int(b.next);
    acted |= a.text.front() != b.text.front();
  }
  void close() {
    helped += delta > 0;
    hurt += delta < 0;
    pages += acted;
    acted = false;
    delta = 0;
  }
  void emit(std::ostream &o) const {
    for (Id x : {answered, changed, moves, next, gain, loss, exact, exact_gain,
                 exact_loss, six, six_gain, six_loss, stop, premature, real,
                 count, pages, helped, hurt})
      o << '\t' << x;
    o << '\n';
  }
};
struct Totals {
  Id n = 0, pages = 0, real_six = 0, stop = 0, seen = 0;
  bool active = false;
  std::array<Count, methods> v{};
  Count two_one, three_two, three_one, three_gap, three_skip, skip_one,
      first_weak;
  void add(const Outcomes &h, const Reply &ref, bool pasted) {
    ++n;
    active = true;
    real_six += bool(ref.back());
    stop += !ref.front();
    seen += pasted;
    for (Id j = 0; j < methods; ++j)
      v[j].add(h[j], h[literal], ref);
    two_one.add(h[second], h[first], ref);
    three_two.add(h[third], h[second], ref);
    three_one.add(h[third], h[first], ref);
    three_gap.add(h[third], h[gap], ref);
    three_skip.add(h[third], h[skip], ref);
    skip_one.add(h[skip], h[first], ref);
    first_weak.add(h[third], h[weak_first], ref);
  }
  void close() {
    if (active) {
      ++pages;
      for (auto &stat : v)
        stat.close();
      for (auto p : {&two_one, &three_two, &three_one, &three_gap, &three_skip,
                     &skip_one, &first_weak})
        p->close();
      active = false;
    }
  }
  void emit(std::ostream &o, const std::string &group) const {
    auto row = [&](std::string_view method, std::string_view basis,
                   const Count &c) {
      o << group << '\t' << method << '\t' << basis << '\t' << n << '\t'
        << pages << '\t' << real_six << '\t' << stop << '\t' << seen;
      c.emit(o);
    };
    for (Id i = 0; i < methods; ++i)
      row(names[i], "literal", v[i]);
    row("second", "first", two_one);
    row("third", "second", three_two);
    row("third", "first", three_one);
    row("third", "gap", three_gap);
    row("third", "skip", three_skip);
    row("skip", "first", skip_one);
    row("third", "weak_first", first_weak);
  }
};
struct Report {
  const Sources &data;
  const Lexicon &links;
  std::map<std::string, Totals> table;
  std::ofstream actions, signs;
  std::vector<bool> done;
  Report(const Sources &d, const Lexicon &l, const Path &dir)
      : data(d), links(l), actions(dir / "actions.tsv"),
        signs(dir / "pages.tsv"), done(l.links.size()) {
    actions.exceptions(std::ios::badbit | std::ios::failbit);
    signs.exceptions(std::ios::badbit | std::ios::failbit);
    actions << "page\tcut\tlink\tlevel\tright\twidth\tkept\tn\tsupport\toutside"
               "\tunpaired\twider\tnew_left\tnew_true\tnew_"
               "offer\tbase\tanswer\tref\thit\tchange\tsix\tfirst_"
               "change\tsecond_change\tgap_change\n";
    signs
        << "page\tn\tclean\tshort_"
           "matches\tbacked\tliteral\tfirst\tsecond\tthird\tgap\tgain\tloss\n";
  }
  bool known(Text prior, Id next) const {
    if (!next)
      return false;
    Words phrase(prior.begin(), prior.end());
    phrase.push_back(next);
    return data.local.ending(phrase).width == phrase.size() ||
           data.other.ending(phrase).width == phrase.size();
  }
  void check(Id page, const Rows &prompts, std::span<const Receipt> entries,
             bool clean) {
    auto text = prompts.row(page);
    require(entries.size() == text.size(), "receipt misalignment");
    bool short_only =
        std::ranges::all_of(entries, [](auto &e) { return e.width < 12; });
    std::array<Id, methods> correct{};
    Id acts = 0, gain = 0, loss = 0;
    bool first_in_page = true;
    Outcomes h;
    h.reserve(methods);
    for (Id i = 0; i < text.size(); ++i) {
      auto &e = entries[i];
      auto ref = prompts.after(prompts.starts[page] + i);
      auto prefix = text.first(i + 1);
      bool seen = ref.back() && entries[i + limit].width >= limit;
      h.clear();
      for (Id j = 0; j < methods; ++j) {
        if (j != literal && j > literal && e.origin[j] == e.origin[literal])
          h.push_back(h[literal]);
        else
          h.emplace_back(data.answer(e.origin[j]), ref);
        correct[j] += h.back().next;
      }
      auto add = [&](const std::string &name) {
        table[name].add(h, ref, seen);
      };
      add("all");
      if (clean)
        add("clean");
      if (clean && short_only)
        add("clear");
      if (!ref.front())
        add("end");
      else if (ref.front() < data.letters.size() && data.letters[ref.front()])
        add("letters");
      if (i >= 11)
        add("past_12");
      if (ref.back())
        add("six_real");
      if (i + 1 < text.size() && entries[i + 1].width < 2)
        add("unseen_pair");
      if (e.link == no_word)
        continue;
      add("proposed");
      auto &x = links.links.at(e.link);
      Id width = trim(x.y).size() + e.right;
      bool new_left = e.width <= width;
      bool new_true = ref.front() && entries[i + 1].width <= width;
      if (new_true)
        add("proposed_new_true");
      if (!e.backed) {
        add("unsupported");
        continue;
      }
      add("backed");
      ++acts;
      if (clean && short_only)
        add("backed_clear");
      if (e.width < e.kept)
        add("wider");
      else
        add("equal");
      require(e.width <= e.kept, "alignment lost literal evidence");
      if (new_left)
        add("new_left");
      if (new_true)
        add("new_true");
      if (!e.right && new_true)
        add("new_true_direct");
      Id offer = h[third].text.front();
      bool new_offer = offer && !known(prefix.last(width), offer);
      if (new_offer)
        add("new_offer");
      if (new_offer && !e.right)
        add("new_offer_direct");
      if (first_in_page) {
        add("first_in_page");
        first_in_page = false;
      }
      if (!done[e.link]) {
        add("first_link");
        done[e.link] = true;
      }
      if (e.first_link == no_word)
        add("no_first");
      if (e.second_link == no_word)
        add("no_second");
      if (e.right == 0)
        add("right_0");
      if (e.right == 1)
        add("right_1");
      if (e.right == 2)
        add("right_2");
      if (trim(x.x).size() != trim(x.y).size())
        add("unequal_phrase");
      if (e.independent >= 2)
        add("independent_sites");
      if (h[literal].text.front() != offer)
        add("changed");
      add("round_" + std::to_string(x.level));
      gain += h[third].next > h[literal].next;
      loss += h[third].next < h[literal].next;
      actions << page << '\t' << i + 1 << '\t' << e.link << '\t' << x.level
              << '\t' << e.right << '\t' << e.width << '\t' << e.kept << '\t'
              << e.n << '\t' << e.support << '\t' << e.other_pages << '\t'
              << e.independent << '\t' << (e.kept > e.width) << '\t' << new_left
              << '\t' << new_true << '\t' << new_offer << '\t'
              << h[literal].text.front() << '\t' << offer << '\t' << ref.front()
              << '\t' << h[third].next;
      for (int v : {int(h[third].next) - int(h[literal].next),
                    int(h[third].six) - int(h[literal].six),
                    int(h[third].next) - int(h[first].next),
                    int(h[third].next) - int(h[second].next),
                    int(h[third].next) - int(h[gap].next)})
        actions << '\t' << v;
      actions << '\n';
    }
    signs << page << '\t' << text.size() << '\t' << clean << '\t' << short_only
          << '\t' << acts;
    for (auto j : {literal, first, second, third, gap})
      signs << '\t' << correct[j];
    signs << '\t' << gain << '\t' << loss << '\n';
    require(int(gain) - int(loss) ==
                int(correct[third]) - int(correct[literal]),
            "unrecorded change");
    for (auto &[_, t] : table)
      t.close();
  }
  void finish(const Path &dir) {
    signs.close();
    actions.close();
    std::ofstream summary(dir / "writer.tsv");
    summary.exceptions(std::ios::badbit | std::ios::failbit);
    summary
        << "subset\tmethod\tbase\tn\tpages\tsix_real\tis_end\tseen_"
           "six\tanswered\tchanged\tmoves\tnext\tgain\tloss\texact\texact_"
           "gain\texact_loss\tsix\tsix_gain\tsix_"
           "loss\tstop\tpremature\treal\tcount\tchanged_pages\thelped\thurt\n";
    for (auto &[name, entry] : table)
      entry.emit(summary, name);
    summary.close();
  }
};
} // namespace
int main(int argc, char **argv) try {
  require(argc == 5,
          "expected indexes, decisions, edition and clean page list");
  Path folder(argv[1]), dir(argv[2]);
  std::string side = argv[3];
  Sources data(folder, side);
  Lexicon links(folder, side == "simple");
  Rows prompts(dir / "given");
  std::ifstream answers(dir / "answers", std::ios::binary);
  answers.exceptions(std::ios::badbit | std::ios::failbit);
  require(std::filesystem::file_size(dir / "answers") ==
              prompts.tokens() * sizeof(Receipt),
          "invalid receipt size");
  std::vector<bool> clean(prompts.pages());
  std::ifstream list(argv[4]);
  require(bool(list), "missing clean list");
  Id index;
  while (list >> index)
    clean.at(index) = true;
  require(list.eof(), "invalid clean list");
  Report report(data, links, dir);
  for (Id page = 0; page < prompts.pages(); ++page) {
    std::vector<Receipt> entries(prompts.row(page).size());
    if (!entries.empty())
      answers.read(reinterpret_cast<char *>(entries.data()),
                   entries.size() * sizeof(Receipt));
    report.check(page, prompts, entries, clean[page]);
  }
  report.finish(dir);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
