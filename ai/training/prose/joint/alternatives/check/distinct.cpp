// Count alternatives once per context or article and verify nested witnesses.
#include "validation.hpp"
#include <iostream>

namespace audit {
bool less(Span a, Span b) { return compare(a, b) < 0; }

void nested(Id i, Support small, Support large) {
  auto contains = [](Id subset, Id total) {
    return !subset || (total && total <= subset);
  };
  if (small.pages > large.pages || small.answers > large.answers ||
      small.author > large.author || small.before > large.before ||
      small.after > large.after || !contains(small.first, large.first) ||
      !contains(small.first_before, large.first_before) ||
      !contains(small.first_after, large.first_after))
    fail(i, "has non-nested support");
}

// For each kind of hit, remember just the first two distinct article starts.
// Excluding one article then requires at most the second address.
struct Witness {
  Id pages = 0, last = missing, first = 0, second = 0, first_page = missing;
  void add(const Record &r) {
    if (r.page == last)
      return;
    last = r.page;
    if (++pages == 1) {
      first = r.i + 1;
      first_page = r.page;
    } else if (pages == 2) {
      second = r.i + 1;
    }
  }
  Id other(Id p) const { return p == first_page ? second : first; }
};

struct Local {
  bool before = false, after = false;
  Id exclusive = 0;
};

class Audit {
  Text text;
  File<Id> pages;
  Id h;
  Ledger whole, five;
  Validation validation;
  std::vector<Span> continuable;

  // Every prefix of these shortened paragraphs has enough author words.
  // Each eligible occurrence of a complete opening belongs to exactly one row.
  void check_occurrences(Span key, Id expected, Id i) const {
    auto a =
        std::lower_bound(continuable.begin(), continuable.end(), key, less);
    auto b = a;
    while (b != continuable.end() && b->size() >= key.size() &&
           compare(b->first(key.size()), key) == 0)
      ++b;
    if (b - a != expected)
      fail(i, "has missing or extra complete-opening changes");
  }

  Reply answer(const Occurrence &o) const {
    Reply value{};
    std::copy_n(text.words.view().begin() + o.start + o.length, h,
                value.begin());
    return value;
  }

  // In the complete view the two decisions depend only on the key. All
  // witness fields can then be reconstructed from this key's author's hits.
  void verify_witnesses(std::span<const Occurrence> group, Id scope) const {
    auto included = [&](const Record &r) { return !scope || (r.flags & 32); };
    Witness all, before, after;
    std::optional<Reply> before_reply, after_reply;
    std::map<Reply, Witness> replies;
    std::map<Id, Local> seen;
    for (auto &o : group) {
      auto &r = whole[o.entry];
      if (!included(r))
        continue;
      auto &local = seen[r.page];
      all.add(r);
      replies[answer(o)].add(r);
      if (r.flags & 8) {
        before_reply = answer(o);
        local.before = true;
        before.add(r);
      }
      if (r.flags & 16) {
        after_reply = answer(o);
        local.after = true;
        after.add(r);
      }
    }
    for (const auto &[reply, witness] : replies)
      if (witness.pages == 1)
        ++seen.at(witness.last).exclusive;
    for (auto &o : group) {
      auto &r = whole[o.entry];
      if (!included(r))
        continue;
      if (bool(r.flags & 8) != (before_reply == answer(o)) ||
          bool(r.flags & 16) != (after_reply == answer(o)) ||
          ((r.flags ^ whole[group.front().entry].flags) & 2))
        fail(r.i, "inconsistent decisions on the identical complete opening");
      const auto &p = seen.at(r.page);
      Support expected{all.pages - 1,
                       Id(replies.size()) - p.exclusive,
                       replies.at(answer(o)).pages - 1,
                       before.pages - p.before,
                       after.pages - p.after,
                       all.other(r.page),
                       0,
                       before.other(r.page),
                       after.other(r.page)};
      if (expected != r.evidence[scope])
        fail(r.i, "has inconsistent complete-opening witnesses");
    }
  }

  std::vector<Occurrence> collect(bool last_five) const {
    const Ledger &ledger = last_five ? five : whole;
    std::vector<Occurrence> sorted;
    sorted.reserve(ledger.size());
    Id row = 0, mate = 0, enough = 0;
    for (Id j = 0; j < ledger.size(); ++j) {
      auto &r = ledger[j];
      if (r.i >= text.tokens() || (j && ledger[j - 1].i >= r.i))
        fail(r.i, "out of order or range");
      while (text.starts[row + 1] - row - 3 <= r.i)
        ++row;
      Id end = r.i + row + 3, n = end - text.starts[row];
      if (!n || (last_five && n < 5) ||
          (h == 6 && text.starts[row + 1] - 1 - end < 6) ||
          validation.eligible_clear(row) != bool(r.flags & 32) ||
          pages[row] != r.page || (r.flags & 24) == 24 || r.flags > 127)
        fail(r.i, "ineligible or contradictory flags");
      if (!(r.flags & 32) && r.evidence[1] != Support{})
        fail(r.i, "has support despite clearance exclusion");
      nested(r.i, r.evidence[1], r.evidence[0]);
      if (last_five) {
        while (mate < whole.size() && whole[mate].i < r.i)
          ++mate;
        if (mate == whole.size() || whole[mate].i != r.i)
          fail(r.i, "missing complete counterpart");
        const Record &other = whole[mate];
        if (r.page != other.page ||
            ((r.flags ^ other.flags) & (4 | 8 | 16 | 32)) ||
            ((r.flags & 2) && !(other.flags & 2)))
          fail(r.i, "inconsistent author outcomes or novelty");
        for (Id s : {0, 1})
          nested(r.i, other.evidence[s], r.evidence[s]);
      }
      enough += n >= 5;
      Id length = last_five ? 5 : n;
      sorted.push_back({j, mate, end - length, length});
    }
    prose::require(enough == five.size(), "Missing five-position decisions");
    auto data = text.words.view();
    std::sort(sorted.begin(), sorted.end(), [data](auto x, auto y) {
      int relation = compare(x.key(data), y.key(data));
      return relation ? relation < 0 : x.entry < y.entry;
    });
    return sorted;
  }

public:
  Audit(prose::Source source, const Path &writers, const Path &issued,
        Id horizon, bool pilot)
      : text(source.target()), pages(source.target() / "pages"), h(horizon),
        whole(issued / ("whole." + std::to_string(h))),
        five(issued / ("five." + std::to_string(h))),
        validation(text, pages, h, source, writers, whole, pilot) {
    prose::require((h == 1 || h == 6) && pages.size() == text.rows() &&
                       text.rows() && std::ranges::is_sorted(pages.view()) &&
                       pages[text.rows() - 1] < text.rows(),
                   "Bad horizon or article numbers");
    for (Id j = 0; j < text.rows(); ++j) {
      Span row = text.row(j);
      if (h == 1)
        continuable.push_back(row);
      else if (row.size() > 6)
        continuable.push_back(row.first(row.size() - 6));
    }
    std::ranges::sort(continuable, less);
  }

  void report(std::ostream &out, bool last_five) {
    Checked stat;
    if (last_five)
      validation.prepare();
    const Ledger &ledger = last_five ? five : whole;
    std::string name = last_five ? "five" : "whole";
    auto sorted = collect(last_five);
    auto data = text.words.view();
    Id n = pages[text.rows() - 1] + 1;
    Panels basic(n), outside(last_five ? n : 0);
    Id distinct = 0, repeated = 0, multiple_pages = 0;
    for (Id j = 0, end; j < sorted.size(); j = end) {
      Span key = sorted[j].key(data);
      for (end = j + 1;
           end < sorted.size() && !compare(sorted[end].key(data), key); ++end)
        ;
      ++distinct;
      repeated += end - j > 1;
      multiple_pages +=
          ledger[sorted[j].entry].page != ledger[sorted[end - 1].entry].page;
      if (!last_five) {
        auto &head = whole[sorted[j].entry];
        check_occurrences(key, end - j, head.i);
        auto group = std::span(sorted).subspan(j, end - j);
        if (group.size() > 1) {
          for (Id s : {0, 1})
            verify_witnesses(group, s);
        } else if (head.evidence != std::array<Support, 2>{}) {
          fail(head.i, "has support despite unique opening");
        }
      }
      validation.verify(std::span(sorted).subspan(j, end - j), ledger,
                        last_five, stat);
      for (Id k = j; k < end; ++k) {
        auto &o = sorted[k];
        auto &r = ledger[o.entry];
        basic.enter(r, nullptr);
        if (last_five)
          outside.enter(r, &whole[o.mate]);
        if (k + 1 == end || r.page != ledger[sorted[k + 1].entry].page) {
          basic.close(k + 1 == end);
          if (last_five)
            outside.close(k + 1 == end);
        }
      }
    }
    basic.write(out, name, h);
    if (last_five)
      outside.write(out, "five_only", h);
    std::cout << h << '\t' << name << '\t' << ledger.size() << '\t' << distinct
              << '\t' << repeated << '\t' << multiple_pages;
    stat.write(std::cout);
    std::cout << '\n';
  }
};
} // namespace audit

int main(int argc, char **argv) {
  try {
    prose::require(argc == 8,
                   "Expected ROOT SPLIT WRITERS ISSUED HORIZON OUTPUT MODE");
    audit::Audit audit({argv[1], argv[2]}, argv[3], argv[4],
                       std::stoul(argv[5]),
                       std::string_view(argv[7]) == "pilot");
    std::ofstream out(argv[6]);
    out.exceptions(std::ios::badbit | std::ios::failbit);
    out << "horizon\tview\tscope\tgroup\tminimum\tunit\tn\tbefore\tafter\tgain"
           "\tloss\n";
    audit.report(out, false);
    audit.report(out, true);
    out.close();
  } catch (std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
  }
}
