// Count ordinary usage on other pages. Only the first occurrence on a page
// can enter the sample, irrespective of its total uses there.
#include "rows.hpp"
#include <charconv>
#include <deque>
#include <unordered_map>

namespace {
using namespace edits;

constexpr Id limit = 64;

// This orders pages for a reproducible sample. Page identity is never used
// to determine similarity.
Wide order(Sample a) {
  Wide x = a.page + 0x9e3779b97f4a7c15ULL;
  x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
  x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
  return x ^ (x >> 31);
}

struct Visits {
  Id pages = 0, last = 0;
  std::vector<Sample> kept;

  bool want(Id page) {
    if (last == page)
      return false;
    last = page;
    ++pages;
    if (kept.size() < limit)
      return true;
    if (order(kept.front()) < order({page, {}}))
      return false;
    std::ranges::pop_heap(kept, {}, order);
    kept.pop_back();
    return true;
  }
  void take(Sample a) {
    kept.push_back(a);
    std::ranges::push_heap(kept, {}, order);
  }
};

struct Names {
  std::unordered_map<Text, Id> ids;
  std::deque<std::string> values;
  explicit Names(Path folder) {
    for (auto &s : lines(folder / "sides"))
      id(s);
    check(values.size() >= 3 && values[1] == "\1" && values[2] == "\2",
          "Wrong boundary IDs");
  }
  Id id(Text s) {
    if (auto p = ids.find(s); p != ids.end())
      return p->second;
    Id i = values.size();
    values.emplace_back(s);
    ids.emplace(values.back(), i);
    return i;
  }
  void save(Path folder) const {
    std::ofstream out(folder / "forms");
    out.exceptions(std::ios::badbit | std::ios::failbit);
    for (const auto &s : values)
      out << s << '\n';
    out.close();
  }
};

struct Starts {
  Id single = 0, more = 0;
};

struct Survey {
  Names names;
  std::unordered_map<Text, Starts> first;
  std::unordered_map<Text, Id> phrases;
  std::vector<Visits> terms;
  std::vector<Text> row;
  Wide positions = 0;
  explicit Survey(Path folder, const std::vector<std::string> &labels)
      : names(folder), terms(labels.size()) {
    for (Id i = 1; i < labels.size(); ++i) {
      Text s = labels[i];
      auto k = s.find(' ');
      Starts &start = first[s.substr(0, k)];
      if (k == Text::npos) {
        start.single = i;
      } else {
        start.more |= (1u << std::ranges::count(s, ' '));
        phrases.emplace(s, i);
      }
    }
  }
  void take(Id i, Id page, Id l, Id r) {
    auto &word = terms[i];
    if (!word.want(page))
      return;
    word.take(
        {page,
         {l > 1 ? names.id(row[l - 2]) : 0, names.id(row[l - 1]),
          names.id(row[r]), r + 1 < row.size() ? names.id(row[r + 1]) : 0}});
  }
  void read_row(Text text) {
    auto k = text.find('\t');
    if (k == Text::npos)
      throw std::runtime_error("Missing row");
    Id page = 0;
    auto [end, ec] = std::from_chars(text.data(), text.data() + k, page);
    if (end != text.data() + k || ec != std::errc{} || !page)
      throw std::runtime_error("Bad page");
    row.clear();
    row.emplace_back("\1");
    words(text.substr(k + 1), [&](Text w) { row.push_back(w); });
    row.emplace_back("\2");
    positions += row.size() - 2;
    for (Id i = 1; i + 1 < row.size(); ++i) {
      auto p = first.find(row[i]);
      if (p == first.end())
        continue;
      auto [one, widths] = p->second;
      if (one)
        take(one, page, i, i + 1);
      if (!widths)
        continue;
      for (Id w = 1; w <= 2 && i + w + 1 < row.size(); ++w) {
        if (!(widths & (1u << w)))
          continue;
        auto first_char = row[i].data();
        Text last = row[i + w];
        Text s(first_char, last.data() + last.size() - first_char);
        auto phrase = phrases.find(s);
        if (phrase != phrases.end())
          take(phrase->second, page, i, i + w + 1);
      }
    }
  }
  void save(Path folder) {
    File samples(folder / "samples"), ranges(folder / "ranges");
    Id next = 0, seen = 0, full = 0;
    for (auto &t : terms) {
      ranges.put(Range{next, t.pages});
      std::ranges::sort(t.kept, {}, &Sample::page);
      for (auto &s : t.kept) {
        samples.put(s);
        ++next;
      }
      seen += t.pages > 0;
      full += t.pages >= limit;
    }
    ranges.put(Range{next, 0});
    samples.close();
    ranges.close();
    names.save(folder);
    std::cout << "positions seen full sampled tokens_for_positions\n"
              << positions << ' ' << seen << ' ' << full << ' ' << next << ' '
              << names.values.size() << '\n';
  }
};
} // namespace

int main(int argc, char **argv) try {
  check(argc == 2, "Supply the training folder");
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  Path folder = argv[1];
  auto labels = lines(folder / "centers");
  Survey survey(folder, labels);
  std::string line;
  while (std::getline(std::cin, line))
    survey.read_row(line);
  check(std::cin.eof(), "Incomplete sample");
  survey.save(folder);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
