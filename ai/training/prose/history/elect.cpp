// Materialize column decisions without opening any reference positions.
#include "tie.hpp"
using namespace history;
using namespace history::ties;
int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  File<Id> train(f.index() / "text");
  File<Pick> records(f.source("ties"));
  prose::Binary ballot(f.path("J-vote")), frame(f.path("J-frame")),
      count(f.path("J-count")), both(f.path("J-both")), full(f.path("J-full")),
      global(f.path("J-global")), real(f.path("J-all")),
      control(f.path("T-any"));
  for (auto &r : records.view()) {
    auto emit = [&](Method m, prose::Binary &out) {
      if (r.methods & (Wide{1} << m))
        out.add(prose::Written{r.number, read(train.view(), r.origin)});
    };
    emit(Article, ballot);
    emit(Frame, frame);
    emit(Frequency, count);
    emit(JointCount, both);
    emit(Full, full);
    emit(Global, global);
    emit(AllLocal, real);
    emit(TrainAny, control);
  }
  for (auto *file :
       {&ballot, &frame, &count, &both, &full, &global, &real, &control})
    file->close();
}
