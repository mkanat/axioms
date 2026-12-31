// Count a string as seen if the sequence of its letters occurs anywhere
// in a supplied lead, even inside a word or across punctuation and spaces.
// Every bucket match receives a full byte comparison.
#include "feedback.hpp"
#include <cstring>
#include <iostream>

using namespace revision;

namespace {
using View = std::string_view;
constexpr Id minimum = 10;

struct Names {
  File<char> chars;
  std::vector<Id> starts{0};
  explicit Names(const Path &folder) : chars(folder / "spelling") {
    require(chars.size() < missing, "Too many characters");
    for (Id i = 0; i < chars.size(); ++i)
      if (chars[i] == '\n')
        starts.push_back(i + 1);
    require(starts.size() > 1 && starts[1] == 1 &&
                starts.back() == chars.size(),
            "Incomplete alphabet table");
  }
  std::string letters(Span words) const {
    std::string result;
    result.reserve(words.size() * 5);
    for (Id word : words) {
      require(word < starts.size() - 1, "Invalid spelling");
      result.append(chars.view().data() + starts[word],
                    starts[word + 1] - starts[word] - 1);
    }
    return result;
  }
};

Count key(const char *p) {
  Count out;
  std::memcpy(&out, p, sizeof(out));
  return out;
}
constexpr Id bits = 22;
Id bucket(Count k) {
  return (((k ^ (k >> 29)) * 0x9e3779b97f4a7c15ULL) >> (64 - bits));
}
struct Query {
  Id number, width, written, letters, old, prefix, train = 0, next = missing;
  Count lead = 0;
  std::string text;
};
struct Table {
  const Names &names;
  std::vector<Query> records;
  std::vector<Id> head;
  explicit Table(const Names &source)
      : names(source), head(1 << bits, missing) {}
  void add(Id number, Id width, bool written, Span answer, View old,
           View visible) {
    if (answer.size() < width || !answer[width - 1] ||
        answer.front() == missing)
      return;
    auto text = names.letters(answer.first(width));
    Id n = std::ranges::count_if(text, [](unsigned char c) {
      return (c & 0xc0) != 0x80; // every UTF-8 initial byte starts a letter
    });
    Id i = records.size();
    records.push_back(
        {number, width, Id(written), n, Id(old.find(text) != View::npos),
         Id(visible.find(text) != View::npos), 0, missing, 0, std::move(text)});
    auto &q = records.back();
    if (n >= minimum && !q.old && !q.prefix) {
      q.lead = key(q.text.data());
      Id b = bucket(q.lead);
      q.next = head[b];
      head[b] = i;
    }
  }
  void search(View text) {
    for (size_t i = 0; i + sizeof(Count) <= text.size(); ++i) {
      auto k = key(text.data() + i);
      Id *entry = &head[bucket(k)];
      while (*entry != missing) {
        auto &q = records[*entry];
        if (q.lead == k && text.substr(i, q.text.size()) == q.text) {
          q.train = 1;
          *entry = q.next;
        } else
          entry = &q.next;
      }
    }
  }
  void scan(const Text &source) {
    for (Id row = 0; row < source.rows(); ++row) {
      search(names.letters(source.row(row)));
      if ((row + 1) % 1000000 == 0)
        std::cerr << row + 1 << " leads scanned\n";
    }
  }
  void save(const Path &path) const {
    Binary data(path / "letter_checks");
    Id retained = 0, unseen = 0;
    for (const auto &q : records) {
      bool eligible = q.letters >= minimum && !q.old && !q.prefix;
      retained += eligible;
      unseen += eligible && !q.train;
      std::array<Id, 7> row{q.number,
                            q.width,
                            q.written,
                            q.letters,
                            q.old,
                            q.prefix,
                            eligible ? q.train : missing};
      data.add(row);
    }
    data.close();
    std::cout << records.size() << " responses, " << retained
              << " needing a training lookup, " << unseen
              << " absent as pure letters\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 3, "Expected training and question folders");
  Leads training(argv[1]), questions(argv[2]);
  Path path = Path(argv[2]) / "written";
  Names names(path);
  Issued issued(path);
  File<PanelDrafts> packets(path / "drafts");
  Table table(names);
  Id n = 0, at = 0;
  for (Id row = 0; row < questions.current.rows(); ++row) {
    auto old = names.letters(questions.old.row(row));
    auto now = questions.current.row(row);
    for (Id i = 1; i <= now.size(); ++i, ++n) {
      bool selected = issued.receipts[n].record.flags & 1;
      bool long_prompt = at < packets.size() && packets[at].number == n;
      if (!selected && !long_prompt)
        continue;
      auto prefix = names.letters(now.first(i));
      if (selected) {
        table.add(n, 6, false, now.subspan(i), old, prefix);
        table.add(n, 6, true, issued.reply(n, marked), old, prefix);
      }
      if (long_prompt) {
        auto &draft = packets[at++].written[3]; // marked6
        for (Id k : {12, 36}) {
          table.add(n, k, false, now.subspan(i), old, prefix);
          table.add(n, k, true, Span(draft.words).first(draft.n), old, prefix);
        }
      }
    }
  }
  require(at == packets.size(), "Unassigned draft");
  table.scan(training.current);
  table.scan(training.old);
  table.save(path);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
