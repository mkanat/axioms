// Included by replay.cpp. Keep the target evidence entirely separate from
// the placements where the two versions are aligned.
struct Baselines {
  struct Position {
    View row;
    int offset;
  };
  using Actions = std::map<Symbol, Symbol>;
  using Counts = std::map<Symbol, std::map<Symbol, int>>;
  using Frames = std::map<std::pair<Symbol, Symbol>, std::set<Symbol>>;
  Actions loose, paired;
  std::map<Symbol, std::vector<Position>> last;
  std::map<std::tuple<Text, Symbol, int>, Text> resolved;

  // Iterate through forms with at least two occurrences. Accept only a
  // strict winner. An omitted singleton can never tie such a winner.
  static Actions changes(const Counts &counts) {
    Actions out;
    for (auto &[x, neighbors] : counts) {
      std::vector<std::pair<int, Symbol>> large;
      for (auto [y, n] : neighbors)
        if (n > 1)
          large.emplace_back(n, y);
      std::ranges::sort(large, std::greater<>{});
      if (!large.empty() &&
          (large.size() == 1 || large[0].first > large[1].first))
        out[x] = large.front().second;
    }
    return out;
  }

  explicit Baselines(const std::vector<Pair> &train, const Evidence &final) {
    Frames a, b;
    auto note = [](Frames &frames, View v) {
      for (int i = 0; i < int(v.size()) - 1; ++i)
        frames[{at(v, i - 1), v[i + 1]}].insert(v[i]);
    };
    for (auto &[left, right] : train) {
      note(a, left);
      note(b, right);
      for (int i = 0; i < int(right.size()); ++i)
        last[at(right, i - 1)].push_back({right, i});
    }
    Counts free, fixed;
    for (auto &[neighbors, words] : b) {
      auto p = a.find(neighbors);
      if (words.size() > 16 || p == a.end() || p->second.size() > 16)
        continue;
      for (auto y : words)
        for (auto x : p->second)
          ++free[x][y];
    }
    for (auto &[x, sites] : final.by_first)
      for (auto &s : sites)
        if (s.z.n == 1 && s.z.m == 1)
          ++fixed[x][s.b[s.z.b]];
    loose = changes(free);
    paired = changes(fixed);
  }

  Text seek(View before, Symbol after, int width) const {
    auto p = last.find(at(before, int(before.size()) - 1));
    if (p == last.end())
      return {};
    int top = 0, next = 0;
    std::vector<std::pair<int, View>> pool;
    for (auto [line, j] : p->second) {
      if (after != outside && at(line, j + 1) != after)
        continue;
      int agree = 1;
      while (agree < 12 && at(line, j - agree - 1) ==
                               at(before, int(before.size()) - agree - 1))
        ++agree;
      // No group below the running second-highest depth could qualify.
      if (agree < next)
        continue;
      next = std::max(next, std::min(top, agree));
      top = std::max(top, agree);
      pool.emplace_back(agree, line.substr(j, width));
    }
    if (!next)
      return {};
    std::map<View, int> counts;
    int highest = 0;
    for (auto &[n, word] : pool)
      if (n >= next)
        highest = std::max(highest, ++counts[word]);
    if (after != outside &&
        (highest < 2 ||
         std::ranges::count_if(
             counts, [&](auto &v) { return v.second == highest; }) > 1))
      return {};
    for (auto &[n, word] : pool)
      if (n >= next && counts[word] == highest)
        return Text(word);
    throw std::logic_error("Missing winner");
  }

  Text choice(View history, Symbol after, int width) {
    if (history.size() > 12)
      history.remove_prefix(history.size() - 12);
    auto [p, fresh] =
        resolved.try_emplace(std::tuple(Text(history), after, width));
    if (fresh)
      p->second = seek(history, after, width);
    return p->second;
  }

  void check(const Lexicon &v, View a, Text prefix, int cap, int projected,
             int placed) {
    auto emit = [&](View s) { std::cout << '\t' << v.show(s); };
    for (int w : {6, 1}) {
      Text current = prefix;
      int left = cap;
      while (left) {
        auto add = choice(current, outside, std::min(left, w));
        current += add;
        if (add.empty() || add.back() == finish)
          break;
        left -= int(add.size());
      }
      emit(View(current).substr(prefix.size()));
    }
    Text path = prefix;
    for (int j = projected; j < int(a.size()) && j < projected + cap; ++j) {
      auto add = a[j] == finish ? Text{} : choice(path, a[j + 1], 1);
      path += add.empty() ? a[j] : add.front();
    }
    emit(View(path).substr(prefix.size()));
    auto apply = [&](int x, const Actions &map) {
      Text result;
      for (Symbol code : a.substr(x, cap))
        result += map.contains(code) ? map.at(code) : code;
      emit(result);
    };
    apply(projected, loose);
    apply(placed, paired);
  }
};
