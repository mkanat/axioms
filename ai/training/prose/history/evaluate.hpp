// Gold positions and overlap information enter here, after all ballots close.
#pragma once
#include "choices.hpp"
#include "metrics.hpp"

namespace history {
struct Exposure {
  bool clear, separate, initial, centered;
  Id visible, earlier;
};

struct Evaluation {
  File<Id> original, permuted, six;
  File<std::array<Id, 2>> rows;
  Input in;
  Records<Local> local;
  Records<Reply> one, three;
  explicit Evaluation(const Files &f)
      : original(f.index() / "text"), permuted(f.source("permuted")),
        six(f.table("overlap", "six")), rows(f.table("overlap", "rows")), in(f),
        local(f.source("local")), one(f.table("literal", "one")),
        three(f.table("literal", "three")) {
    require(permuted.size() == in.text.size() && six.size() == in.tokens() &&
                rows.size() == in.rows(),
            "Incorrect exposure records");
  }

  template <class F> void visit(F observe) {
    Id n = 0, earlier = 0;
    std::vector<Local> choices;
    std::vector<Reply> a, b;
    for (Id r = 0; r < in.rows(); ++r) {
      if (in.initial(r))
        earlier = 0;
      Id begin = in.first(r), size = in.stop(r) - begin;
      choices.clear();
      a.clear();
      b.clear();
      Id longest = 0;
      for (Id i = 0; i < size; ++i) {
        choices.push_back(local.get());
        a.push_back(one.get());
        b.push_back(three.get());
        longest = std::max(longest, choices.back().prior.width);
      }
      bool whole = choices.back().prior.width == size;
      bool clear = !rows[r][0] && !rows[r][1];
      for (Id i = 0; i < size; ++i, ++n) {
        Id p = begin + i;
        Alternatives replies(in.text.first(p + 1), permuted.view().first(begin),
                             original.view(), choices[i], a[i], b[i]);
        Exposure e{clear,         !whole && longest < 32,
                   in.initial(r), i + 8 < size && a[i + 8].width >= 16,
                   i + 1,         earlier};
        Target t{in.pages[r], size - i - 1, read(in.text, p), false, false,
                 false,       false};
        require((six[n] != missing) == t.six(), "Missing exposure check");
        if (t.six()) {
          // At i+6 a same-row voter must end at or before i. Therefore
          // this check includes only Collections already visible at i.
          auto &end = choices[i + horizon];
          t.training = six[n] != 0;
          t.earlier = end.prior.width >= horizon;
          t.same = end.same.width >= horizon;
          t.words = std::all_of(t.gold.begin(), t.gold.end(),
                                [&](Id id) { return in.letters[id]; });
          require(t.training == (a[i + horizon].width >= horizon),
                  "Inconsistent literal six");
        }
        observe(n, p, e, t, replies, choices[i]);
      }
      earlier += size;
      if ((r + 1) % 50000 == 0)
        std::cerr << "Rows " << r + 1 << " cuts " << n << '\n';
    }
    require(n == in.tokens(), "Incomplete observations");
    local.close();
    one.close();
    three.close();
  }
};
} // namespace history
