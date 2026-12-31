// Several ambiguous spellings, a losing address, and a late unsupported
// change after two distinct observations stop agreeing.
#include "read.hpp"

int main() {
  using namespace carry;
  constexpr Id x = 4, y = 6, b = 3;
  for (bool duplicate : {true, false}) {
    Id earlier = duplicate ? x : 2;
    std::array prompt{1u, earlier, b, x, 5u};
    std::vector<Id> text{0, 0};
    std::vector<gap::Site> eligible;
    auto add = [&](Id at, Id from, Id first, Id later) {
      std::array source = prompt;
      source[source.size() - at] = from;
      text.insert(text.end(), source.begin(), source.end());
      eligible.push_back({Id(text.size() - 1), 5, at});
      text.insert(text.end(), {first, 9, from, 10, 11, 12, later, from, 0});
    };
    add(2, y, y, 13);
    add(2, b, b, 14);
    add(2, 7, 8, 15);
    if (duplicate)
      add(4, 16, 16, 17);
    placement::Record start{};
    start.site = eligible.front().p;
    start.x = x;
    start.y = y;
    start.mask = 5;
    start.length = 5;
    start.d = 2;
    start.n = eligible.size();
    start.place = start.exact = {2, 3};
    Construct build{text, {}};
    auto r = build.issue(start, prompt, eligible, [](Id p) { return p; });
    auto &v = r.vote;
    require(r.fixed_x == duplicate && r.fixed_y == 1 && v[designated].n == 2 &&
                v[exact].n == 2 && v[unlinked].n == 1 && v[free_last].n == 3 &&
                v[other].n == duplicate && v[strict].n == !duplicate &&
                v[incidental].n == 1u + duplicate,
            "Changed the designated positions");
    require(v[designated].words == Tail{9, y, 10, 11, 12, 13, y} &&
                v[supported].words == Tail{9, x, 10, 11, 12, 13, y} &&
                v[always].words == Tail{9, x, 10, 11, 12, 13, x} &&
                v[supported].marks == 2 && v[always].marks == 66 &&
                v[always].words == v[after_vote].words &&
                v[always].words == v[donor_replace].words &&
                v[supported].left == 1,
            "Lost page support, tied source order or End boundary");
    auto same = build.issue(start, prompt, eligible, [](Id) { return 1u; });
    require(!same.vote[supported].marks &&
                same.vote[supported].words == same.vote[designated].words,
            "One page confirmed another return");
  }
}
