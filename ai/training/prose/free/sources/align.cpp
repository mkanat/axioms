// Find actual contiguous witnesses at every position of each issued draft.
// A query is one opening followed by all distinct bodies for that opening.
#include "../../literal/catalog.hpp"
#include <iostream>
#include <unordered_map>

namespace sources {
using literal::Id;
using literal::Map;
using literal::Path;
using literal::Training;
using literal::View;
using literal::live::Catalog;
using literal::live::Layout;
using Postings = std::unordered_map<Id, std::vector<Id>>;

struct Match {
  // An absolute position witnessing width. Some shorter ending may occur
  // immediately before End even when the widest one never does.
  Id width = 0, site = 0, terminal = 0;

  void inspect(View text, View query, Id p, Id d, bool boundary) {
    while (d < query.size() && text[p - d] == query[query.size() - 1 - d])
      ++d;
    if (d > width) {
      width = d;
      site = p;
    }
    if (boundary)
      terminal = std::max(terminal, d);
  }
};

struct Row {
  Match train, earlier, prefix;
};
static_assert(sizeof(Row) == 9 * sizeof(Id));

// Count every possible occurrence via the same index as the literal reader.
// Common endings give an exact count at End and a ready witness. Below the
// catalog threshold compare every remaining site directly.
Match widest(const Layout &db, View query) {
  Match result;
  Id node = 0;
  auto text = db.train.text;
  for (Id d = 1; d <= query.size(); ++d) {
    Id token = query[query.size() - d], next = db.next(node, token);
    if (!next) {
      for (Id p : db.rest(node, token))
        result.inspect(text, query, p, d, !text[p + 1]);
      break;
    }
    node = next;
    const auto &e = db.entries[node];
    result.width = d;
    result.site = e.choice.whole;
    if (e.ends)
      result.terminal = d;
  }
  return result;
}

Match seen(View text, const Postings &table, View query, bool complete) {
  Match result;
  auto sites = table.find(query.back());
  if (sites != table.end())
    for (Id p : sites->second)
      result.inspect(text, query, p, 1, complete && !text[p + 1]);
  return result;
}

void run(const Path &base, const Path &folder, std::istream &in,
         std::ostream &out) {
  Training t(base / "links" / "index", base / "prose" / "train" / "pages");
  Catalog db(base / "prose" / "literal" / "catalog", t);
  Map<Id> starts(folder / "starts"), pages(folder / "pages"),
      words(folder / "text");
  auto text = words.data();
  if (starts.n != pages.n + 1 || starts.data().back() != words.n)
    throw std::runtime_error("Invalid paragraph records");
  Id r, cut, count;
  while (in >> r) {
    if (!(in >> cut >> count) || r >= pages.n || !cut || !count)
      throw std::runtime_error("Invalid body count or opening");
    Id a = starts.base[r], end = a + cut;
    if (end <= a || end >= starts.base[r + 1])
      throw std::runtime_error("Invalid cut");
    auto prompt = text.subspan(a, cut);
    Id first = r;
    while (first && pages.base[first - 1] == pages.base[r])
      --first;
    Postings earlier, prefix;
    for (Id p = starts.base[first]; p < a; ++p)
      if (text[p])
        earlier[text[p]].push_back(p);
    for (Id p = a; p < end; ++p) {
      if (!text[p])
        throw std::runtime_error("End in prompt");
      prefix[text[p]].push_back(p);
    }

    Row start{widest(db.table, prompt), {}, {}};
    out.write(reinterpret_cast<const char *>(&start), sizeof(Row));
    std::vector<Id> query(prompt.begin(), prompt.end());
    for (Id i = 0; i < count; ++i) {
      Id size;
      if (!(in >> size) || size > 36)
        throw std::runtime_error("Invalid draft length");
      query.resize(cut);
      for (Id j = 0; j < size; ++j) {
        Id w;
        if (!(in >> w) || !w)
          throw std::runtime_error("Absent or invalid draft word");
        query.push_back(w);
        View body = View(query).subspan(cut);
        Row m{widest(db.table, query), seen(text, earlier, body, true),
              seen(text, prefix, body, false)};
        out.write(reinterpret_cast<const char *>(&m), sizeof(Row));
      }
    }
  }
  if (!in.eof())
    throw std::runtime_error("Unread body records");
}
} // namespace sources

int main(int argc, char **argv) {
  if (argc != 5)
    throw std::runtime_error("Use align BASE SPLIT BODIES RECORDS");
  std::ifstream input(argv[3]);
  std::ofstream output(argv[4], std::ios::binary);
  output.exceptions(std::ios::badbit | std::ios::failbit);
  sources::run(argv[1], sources::Path(argv[1]) / "prose" / argv[2], input,
               output);
  output.close();
}
