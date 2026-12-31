// Publish only changed answers in the shared seven-integer format.
#include "selection.hpp"
using namespace history;

struct Writer {
  prose::Binary out;
  bool whole;
  Id active = 0, changed = 0;
  Writer(const Files &f, bool is_whole)
      : out(f.path(is_whole ? "sixchange" : "change")), whole(is_whole) {}

  void emit(Id n, View visible, View train, Reply t, Reply b) {
    if (!applies(b, t, whole))
      return;
    ++active;
    auto answer = b.answer(visible, !whole);
    if (answer != t.answer(train, !whole)) {
      out.add(prose::Written{n, answer});
      ++changed;
    }
  }

  void finish(Id n) {
    out.close();
    bool three = whole ? three_whole : three_pages;
    std::cerr << (three ? "Three " : "One ") << (whole ? "whole" : "column")
              << ", rule " << labels[whole ? collection : chosen]
              << ", requests " << n << ", active " << active << ", changed "
              << changed << '\n';
  }
};

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  Input in(f);
  File<Id> train(f.index() / "text");
  Records<Local> local(f.source("local"));
  Records<Reply> one(f.table("literal", "one")),
      three(f.table("literal", "three"));
  Writer column(f, false), whole(f, true);
  Id n = 0;
  for (Id r = 0; r < in.rows(); ++r)
    for (Id p = in.first(r); p < in.stop(r); ++p, ++n) {
      auto a = one.get(), b = three.get(), joint = local.get().both;
      auto words = in.text.first(p + 1);
      column.emit(n, words, train.view(), three_pages ? b : a, joint);
      whole.emit(n, words, train.view(), three_whole ? b : a, joint);
    }
  require(n == in.tokens(), "Incomplete requests");
  local.close();
  one.close();
  three.close();
  column.finish(n);
  whole.finish(n);
}
