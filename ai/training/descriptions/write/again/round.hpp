// The donor paragraph is provisional in the later rounds. A transferred
// position can participate in an alignment, never in another exchange.
#pragma once
#include "../align.hpp"

namespace again {
using namespace descriptions;

struct Row {
  Seq words;
  std::vector<bool> changed;
  explicit Row(Span text) : words(copy(text)), changed(text.size()) {}
  bool used(Id a, Id n) const {
    for (Id i = a; i < a + n; ++i)
      if (changed.at(i))
        return true;
    return false;
  }
  void replace(Id pos, Id width, Span replacement) {
    words.erase(words.begin() + pos, words.begin() + pos + width);
    words.insert(words.begin() + pos, replacement.begin(), replacement.end());
    changed.erase(changed.begin() + pos, changed.begin() + pos + width);
    changed.insert(changed.begin() + pos, replacement.size(), true);
  }
};
struct Work {
  Row current, prior, small;
  Work(Span p, Span l, Span d) : current(p), prior(l), small(d) {}
  bool free(const Move &m) const {
    return !current.used(m.x, m.w) && !prior.used(m.y, m.v) &&
           !small.used(m.d, m.v);
  }
  Id independent(const Move &m) const {
    Id own = m.agreement();
    for (Id i = 1; i <= m.left; ++i) {
      if (i <= m.x && i <= m.y &&
          (current.changed[m.x - i] || prior.changed[m.y - i]))
        --own;
    }
    for (Id j = 0; j < m.right; ++j) {
      Id a = m.x + m.w + j, b = m.y + m.v + j;
      if (a < current.words.size() && b < prior.words.size() &&
          (current.changed[a] || prior.changed[b]))
        --own;
    }
    return own;
  }
  Moves available(bool require_old) const {
    auto candidates = differences(current.words, prior.words, small.words);
    std::erase_if(candidates, [&](auto &m) {
      return !free(m) || (require_old && independent(m) < 4);
    });
    return choose(candidates);
  }
  void apply(Moves steps, bool displaced = false, bool paragraph_only = false) {
    if (!paragraph_only) {
      std::ranges::sort(steps, std::greater{}, &Move::d);
      for (auto &m : steps)
        small.replace(m.d, m.v, Span(current.words).subspan(m.x, m.w));
    }
    std::ranges::sort(steps, std::greater{}, &Move::y);
    for (auto &m : steps) {
      Id x = m.x;
      if (displaced) {
        if (x + m.w < current.words.size())
          ++x;
        else if (x)
          --x;
      }
      prior.replace(m.y, m.v, Span(current.words).subspan(x, m.w));
      std::fill_n(current.changed.begin() + m.x, m.w, true);
    }
  }
};

// Look for an unmentioned alignment. Only the two paragraphs can support it.
// The original transfer procedure tests every location d in the short row.
// Here the long paragraph supplies both locations and d is set equal to y.
inline Moves absent(const Work &w) {
  Span p = w.current.words, l = w.prior.words, d = w.small.words;
  Moves result;
  for (Id y = 0; y < l.size(); ++y) {
    for (Id x = 0; x < p.size(); ++x) {
      if (p[x] == l[y] || word(p, x - 1) != word(l, y - 1))
        continue;
      Id left = 0;
      while (x > left && y > left && p[x - 1 - left] == l[y - 1 - left])
        ++left;
      left += Id(x == left && y == left);
      for (Id v = 1; v <= extent && y + v <= l.size(); ++v) {
        if (w.prior.used(y, v))
          break;
        for (Id a = 1; a <= extent && x + a <= p.size(); ++a) {
          if (w.current.used(x, a))
            break;
          if (l[y + v - 1] == p[x + a - 1] || word(l, y + v) != word(p, x + a))
            continue;
          Id right = 0;
          while (x + a + right < p.size() && y + v + right < l.size() &&
                 p[x + a + right] == l[y + v + right])
            ++right;
          right += Id(x + a + right == p.size() && y + v + right == l.size());
          if (left + right < 6)
            continue;
          auto old = l.subspan(y, v);
          if (includes(d, old) || includes(p, old) ||
              includes(l, p.subspan(x, a)))
            continue;
          result.push_back({x, y, y, a, v, left, right});
        }
      }
    }
  }
  std::ranges::sort(result, std::greater{}, &Move::rank);
  return choose(result, 6);
}

enum Method {
  initial,
  second,
  repeat,
  independent,
  displace,
  back,
  helper,
  weak,
  methods
};
constexpr std::array labels{"initial",  "second", "repeat", "independent",
                            "displace", "back",   "helper", "weak"};
struct Progress {
  Seq text;
  Id rounds = 0, transfers = 0;
};
inline Progress steps(Work w, bool old = false, bool once = false) {
  Progress answer;
  while (true) {
    auto next = w.available(old);
    if (next.empty())
      break;
    ++answer.rounds;
    answer.transfers += next.size();
    w.apply(next);
    if (once)
      break;
  }
  answer.text = std::move(w.small.words);
  return answer;
}

inline Progress revised(Span p, Span l, Span d, const Moves &first) {
  if (first.empty())
    return {copy(d)};
  Work w(p, l, d);
  w.apply(first);
  return steps(std::move(w));
}
struct Result {
  std::array<Seq, methods> answers;
  Id n = 0, depth = 0, changed = 0, helpers = 0;
  Result(Span p, Span l, Span d) {
    auto possible = differences(p, l, d);
    auto first = choose(possible);
    n = first.size();
    auto base = transfer(p, d, first);
    answers.fill(base);
    answers[weak] = transfer(p, d, choose(possible, 2));
    Work normal(p, l, d);
    if (n) {
      normal.apply(first);
      auto a = steps(normal);
      depth = a.rounds;
      changed = a.transfers;
      answers[repeat] = a.text;
      if (depth) {
        answers[second] = depth == 1 ? a.text : steps(normal, false, true).text;
        answers[independent] = steps(normal, true).text;
        auto left = choose(differences(l, p, a.text));
        if (same(revised(l, p, a.text, left).text, d))
          answers[back] = a.text;
      }
      Work wrong(p, l, d);
      wrong.apply(first, true);
      answers[displace] = steps(std::move(wrong)).text;
    }
    auto extra = absent(normal);
    helpers = extra.size();
    if (helpers) {
      normal.apply(extra, false, true);
      answers[helper] = steps(std::move(normal)).text;
    } else
      answers[helper] = answers[repeat];
  }
};
} // namespace again
