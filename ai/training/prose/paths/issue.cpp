// Issue all proposals before scoring. No target positions beyond a cut are
// passed to the writer. The later calls see only its own extensions.
#include "support.hpp"
#include <iostream>
#include <set>

namespace {
using namespace paths;

struct Step {
  Id mass = missing, width = 0, one_after = 0, three_after = 0;
};
using Trace = std::array<Step, horizon>;
struct Claim {
  Id number, w1, w3, next_sites, next_pages, whole_sites, whole_pages;
  std::array<Id, choices> first;
  std::array<Reply, choices> whole;
  Trace ordinary, extended;
};
static_assert(sizeof(Claim) == 90 * sizeof(Id));

Trace reopen(Writer &writer, Span prefix, Decision d, bool extend) {
  std::vector<Id> words(prefix.begin(), prefix.end());
  Trace result{};
  auto mode = extend ? Mode::extend : Mode::ordinary;
  for (Id i = 0; i < horizon; ++i) {
    Step &step = result[i];
    step.width = extend ? d.next.page_width : d.w3;
    step.mass = writer.first(d.next.origin[extend ? supported : three]);
    if (!step.mass || step.mass == missing)
      break;
    words.push_back(step.mass);
    d = writer.ask(words, i + 1 == horizon ? Mode::widths : mode);
    step.one_after = d.w1;
    step.three_after = d.w3;
    if (d.w1 <= step.width || (extend && d.w3 != step.width + 1))
      throw std::runtime_error("Extension width violated");
  }
  return result;
}

Claim issue(Writer &writer, Id number, Span prefix) {
  auto d = writer.ask(prefix, Mode::initial);
  Claim out{};
  out.number = number;
  out.w1 = d.w1;
  out.w3 = d.w3;
  out.next_sites = d.next.site_width;
  out.next_pages = d.next.page_width;
  out.whole_sites = d.whole.site_width;
  out.whole_pages = d.whole.page_width;
  for (Id j = 0; j < choices; ++j) {
    out.first[j] = writer.first(d.next.origin[j]);
    out.whole[j] = writer.reply(d.whole.origin[j]);
  }
  out.ordinary = reopen(writer, prefix, d, false);
  out.extended = reopen(writer, prefix, d, true);
  return out;
}

using State = std::vector<Id>;

void advance(State &q, Id mass, Id width) {
  q.push_back(mass);
  require(width <= q.size(), "Missing prior state");
  q.erase(q.begin(), q.end() - width);
}

// Every unobserved successor of a six-step trace is at its last real
// decision. Ask once at each such state in order of first appearance.
void continue_from(Writer &writer, const Text &text, const File<Claim> &claims,
                   Binary &out, bool joint) {
  std::set<State> seen;
  std::vector<State> pending;
  Id row = 0;
  for (auto &claim : claims.view()) {
    while (claim.number + row + 3 >= text.starts[row + 1])
      ++row;
    Id end = claim.number + row + 3;
    auto prefix = text.words.view().subspan(end - claim.w3, claim.w3);
    State q(prefix.begin(), prefix.end());
    auto &trace = joint ? claim.extended : claim.ordinary;
    for (auto step : trace) {
      seen.insert(q);
      if (!step.mass || step.mass == missing)
        break;
      advance(q, step.mass, step.three_after);
    }
    if (trace.back().mass && trace.back().mass != missing)
      pending.push_back(std::move(q));
  }

  Id added = 0;
  for (Id depth = horizon; depth < 64 && !pending.empty(); ++depth) {
    std::vector<State> next;
    for (auto &q : pending) {
      if (!seen.insert(q).second)
        continue;
      auto d = writer.ask(q, joint ? Mode::extend : Mode::ordinary);
      require(d.w3 == q.size(), "State lacks support");
      Id mass = writer.first(d.next.origin[joint ? supported : three]);
      Id held = joint ? d.next.page_width : d.w3;
      Id width = 0;
      if (mass && mass != missing) {
        State test = q;
        test.push_back(mass);
        auto after = writer.ask(test, Mode::widths);
        width = after.w3;
        require(after.w1 > held && (!joint || width == held + 1),
                "Invalid reissue from cropped state");
        test.erase(test.begin(), test.end() - width);
        next.push_back(std::move(test));
      }
      out.add(std::array<Id, 6>{Id(joint), depth, d.w3, mass, held, width});
      for (Id word : q)
        out.add(word);
      if (++added == 100000)
        return;
    }
    pending = std::move(next);
  }
}
void run(Source src, bool pilot, const Path &path) {
  Text text(src.target());
  Writer writer(src);
  Binary out(path / "claims");
  Id n = 0, sampled = 0;
  for (Id i = 0; i < text.rows(); ++i) {
    auto row = text.row(i);
    for (Id j = 1; j <= row.size(); ++j, ++n) {
      if (!pilot && (n * 11400714819323198485ull >> 54))
        continue;
      out.add(issue(writer, n, row.first(j)));
      if (!(++sampled % 5000))
        std::cerr << sampled << " replies\n";
    }
  }
  out.close();
  File<Claim> issued(path / "claims");
  Binary more(path / "extra");
  continue_from(writer, text, issued, more, false);
  continue_from(writer, text, issued, more, true);
  more.close();
  std::cerr << sampled << " of " << n << " openings\n";
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected corpus root, split, pilot|full, output");
  auto mode = std::string_view(argv[3]);
  require(mode == "pilot" || mode == "full", "Bad mode");
  run({argv[1], argv[2]}, mode == "pilot", argv[4]);
} catch (std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
