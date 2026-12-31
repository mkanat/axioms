#include "../channel.hpp"
#include "rules.hpp"

namespace {
using namespace combine;

struct Repair {
  struct Suggestion {
    const Page *from;
    Move changed;
    Seq words;
  };
  std::vector<Suggestion> offers;

  Repair(const Page &a, const Sources &s) {
    for (Id j : s.changing) {
      auto &b = s.pages[j];
      if (&a == &b)
        continue;
      for (auto m : differences(b.name, a.name, a.name)) {
        if (m.y != m.d || m.v == a.name.size() || m.w == b.name.size())
          continue;
        auto y = a.name.subspan(m.y, m.v);
        if (!includes(a.prior, y) || includes(a.prompt, y))
          continue;
        auto site = std::ranges::find(b.placed, m.x, &Placement::after);
        if (site == b.placed.end() || site->m.w != m.w ||
            !a.free(m.d, m.v, site->m))
          continue;
        m.x = site->m.x;
        offers.push_back({&b, m, transfer(a.prompt, a.name, Moves{m})});
        break;
      }
    }
  }
  Id report(const Page &a, const Sources &s, Answers &out, Seq &info) const {
    if (offers.empty())
      return 0;
    std::map<Seq, Id> count;
    for (auto &o : offers)
      ++count[o.words];
    auto &v = *std::ranges::max_element(
        offers, {}, [&](auto &q) { return count.at(q.words); });
    auto &m = v.changed;
    out["repair"] = {v.words, missing};
    out["repair_supplier"] = {copy(v.from->name), v.from->q.s.page};
    out["repair_shift"] = {transfer(a.prompt, a.name, Moves{m}, true), missing};
    info.insert(info.end(),
                {v.from->q.s.page, m.x, m.w, m.d, m.v, m.agreement(),
                 count.at(v.words), Id(s.familiar.contains(v.words))});
    return offers.size();
  }
};

struct Trial {
  Answers answers;
  Seq info;
  void joined(const std::string &tag, const Sources &s,
              const Assembly::Table::value_type *v) {
    bool controls = tag != "joined";
    answers[tag] = {};
    if (controls)
      for (auto extra :
           {"left", "right", "neither", "first", "last", "swapped"})
        answers[tag + "_" + extra] = {};
    if (!v) {
      info.insert(info.end(), 21, 0);
      return;
    }
    auto &p = v->second.best;
    auto &l = s.pages[p.left];
    auto &r = s.pages[p.right];
    auto &x = l.placed.front();
    auto &z = r.placed.back();
    auto &t = p.t;
    Id original_a = t.a - x.m.w + x.m.v;
    Id original_b = z.m.d - (z.after - t.b);
    require(same(l.raw_name.subspan(original_a, t.width),
                 r.raw_name.subspan(original_b, t.width)),
            "Changed join");
    info.insert(info.end(), {l.q.s.page,
                             r.q.s.page,
                             x.m.x,
                             x.m.w,
                             x.m.d,
                             x.m.v,
                             z.m.x,
                             z.m.w,
                             z.m.d,
                             z.m.v,
                             original_a,
                             original_b,
                             t.a,
                             t.b,
                             t.width,
                             t.gap,
                             t.edges,
                             p.breaks,
                             p.agreement,
                             v->second.count,
                             Id(s.familiar.contains(v->first))});
    Parts pieces(l, r, p.t);
    require(pieces.make(pieces.first, pieces.last) == v->first,
            "Inconsistent join");
    answers[tag] = {v->first, missing};
    if (controls) {
      answers[tag + "_left"] = {copy(l.name), l.q.s.page};
      answers[tag + "_right"] = {copy(r.name), r.q.s.page};
      answers[tag + "_neither"] = {
          pieces.make(pieces.old_first, pieces.old_last), missing};
      answers[tag + "_first"] = {pieces.make(pieces.first, pieces.old_last),
                                 missing};
      answers[tag + "_last"] = {pieces.make(pieces.old_first, pieces.last),
                                missing};
      answers[tag + "_swapped"] = {pieces.make(pieces.last, pieces.first),
                                   missing};
    }
  }
  Trial(const breadth::Rows &rows, const Written &fallback) {
    auto initial = best(rows, fallback);
    answers["selected"] = initial;
    for (auto name : {"repair", "repair_supplier", "repair_shift"})
      answers[name] = {};
    Sources s(rows);
    Assembly a(s);
    info = {Id(s.pages.size()), s.active,  a.n, Id(a.order.size()),
            a.formed,           a.checked, 0,   initial.donor};
    if (!s.pages.empty()) {
      auto &source = s.find(initial.donor);
      auto n = Repair(source, s).report(source, s, answers, info);
      info[6] = n;
    }
    if (!info[6])
      info.insert(info.end(), 8, 0);
    joined("joined", s, a.order.empty() ? nullptr : a.order.front());
    joined("formed", s, a.novel);
    joined("exclusive", s, a.exclusive);
    require(info.size() == 79 && answers.size() == 19, "Incomplete reply");
  }
  void send() const {
    for (size_t i = 0; i < info.size(); ++i)
      std::cout << (i ? " " : "") << info[i];
    for (auto &[name, a] : answers)
      emit(name, a);
    std::cout << std::endl;
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 2, "Expected training index");
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  Data data(argv[1]);
  auto fallback = Literal(data).ask({}).largest;
  breadth::Rows rows(data);
  Request q;
  while (q.read()) {
    require(q.known.empty(), "Use only blank requests");
    rows.load(q.prompt);
    Trial(rows, fallback).send();
  }
  require(std::cin.eof(), "Input error");
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
