// Each ledger is sorted by request number. A missing answer means no
// proposal. Both the empty file and an explicit first-position End are valid.
#pragma once
#include "rule.hpp"
namespace combined {
struct Config {
  Source source;
  Path external;
  bool pilot;
  Config(Path root, std::string split, bool pilot)
      : source{root, split},
        external(pilot ? root.parent_path() : source.dir()), pilot(pilot) {}
  Path study(const std::string &name, const std::string &key) const {
    Path dir = external / name;
    return (pilot ? dir / "pilot" : dir) / (source.split + "." + key);
  }
};

struct Input {
  File<Written> list;
  size_t k = 0;
  explicit Input(Path p) : list(p) {}
  void read(Id i, Table &t, Option what) {
    if (k < list.size() && list[k].number == i)
      t.put(what, list[k++].proposal);
  }
  void check() const {
    require(k == list.size(), "Out-of-order or excess records");
  }
};
struct Reader {
  bool whole;
  Input literal, movement, history, first, slot, partner, more, extra;
  Reader(const Config &c, bool six)
      : whole(six), literal(c.source.table(
                        "literal", std::string(c.pilot ? "short_" : "strong_") +
                                       (six ? "six" : "next"))),
        movement(c.source.table("returns/support",
                                six ? "whole.replies" : "column.replies")),
        history(c.study("history", six ? "sixchange" : "change")),
        first(c.study("opening", six ? "primary" : "column")),
        slot(c.study("history", "J-rest")),
        partner(c.source.table("partners", "agreement")),
        more(c.study("joint", six ? "six" : "next")),
        extra(c.study("history", "J-both")) {}
  Table read(Id i, const Prior &p) {
    Table t(whole, p);
    literal.read(i, t, strong);
    movement.read(i, t, moved);
    history.read(i, t, article);
    first.read(i, t, opening);
    slot.read(i, t, exchange);
    partner.read(i, t, agreement);
    more.read(i, t, joint);
    extra.read(i, t, frame);
    return t;
  }
  void check() const {
    for (auto *p : {&literal, &movement, &history, &first, &slot, &partner,
                    &more, &extra})
      p->check();
  }
};
} // namespace combined
