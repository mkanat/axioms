// Complete the unfiltered 64-decision trials on a fixed subset of starts.
#include "support.hpp"
#include <iostream>

namespace {
using namespace paths;
// The same numeric layout as the sealed Claim in issue.cpp. The first
// six decisions have already been made for every sampled opening.
using Recorded = std::array<Id, 90>;

struct Step {
  Id mass = missing, width = 0, one_after = 0, three_after = 0;
};
using More = std::array<Step, 64 - horizon>;

More continue_path(Writer &writer, Span prompt, const Recorded &prior,
                   bool joint) {
  More answer{};
  std::vector<Id> words(prompt.begin(), prompt.end());
  Id p = joint ? 66 : 42;
  for (Id j = 0; j < horizon; ++j, p += 4) {
    if (!prior[p] || prior[p] == missing)
      return answer;
    words.push_back(prior[p]);
  }
  auto mode = joint ? Mode::extend : Mode::ordinary;
  auto d = writer.ask(words, mode);
  require(d.w1 == prior[p - 2] && d.w3 == prior[p - 1],
          "Six-step width differs");
  for (Id j = 0; j < answer.size(); ++j) {
    auto &step = answer[j];
    step.width = joint ? d.next.page_width : d.w3;
    step.mass = writer.first(d.next.origin[joint ? supported : three]);
    if (!step.mass || step.mass == missing)
      break;
    words.push_back(step.mass);
    d = writer.ask(words, j + 1 == answer.size() ? Mode::widths : mode);
    step.one_after = d.w1;
    step.three_after = d.w3;
    if (d.w1 <= step.width || (joint && d.w3 != step.width + 1))
      throw std::runtime_error("Retention differs");
  }
  return answer;
}

void run(Source src, bool pilot, const Path &dir) {
  Text target(src.target());
  Writer writer(src);
  File<Recorded> prior(dir / "claims");
  Binary out(dir / "nested");
  Id row = 0, total = 0;
  for (auto &record : prior.view()) {
    Id i = record.front();
    if (i * 11400714819323198485ull >> (pilot ? 58 : 50))
      continue;
    while (i + row + 3 >= target.starts[row + 1])
      ++row;
    auto visible = target.row(row).first(i + row + 3 - target.starts[row]);
    out.add(i);
    for (bool joint : {false, true})
      out.add(continue_path(writer, visible, record, joint));
    ++total;
  }
  out.close();
  std::cerr << total << " nested starts\n";
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5,
          "Expected corpus root, split, pilot|full, output directory");
  run({argv[1], argv[2]}, std::string_view(argv[3]) == "pilot", argv[4]);
} catch (std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
