#include "../breadth/choose.hpp"
#include "../channel.hpp"
#include "order.hpp"

namespace {
using namespace direction;

struct Panel {
  Answers out;
  Seq events;
  void compare(const Pool &pool, const Written &literal,
               const std::string &tag) {
    bool empty = pool.empty();
    Pool shorter = empty ? Pool{} : fixed(pool);
    events.push_back(Id(pool.size()));
    auto store = [&](const std::string &rule, const Written &answer,
                     bool new_count = false) {
      out[rule + tag] = answer;
      if (new_count)
        events.push_back(empty ? 0 : novel(pool, answer));
    };
    store("whole", empty ? literal : whole(pool).finish());
    for (auto order : orders) {
      auto result = empty ? Result{literal} : serial(pool, order, true);
      events.push_back(result.revised);
      std::string name = order.label;
      store(name, empty ? literal : serial(pool, order).answer);
      store("fixed_" + name, empty ? literal : serial(shorter, order).answer);
      store("replan_" + name, result.answer);
    }
    for (auto order : {orders[0], orders[1]}) {
      std::string name = order.label;
      store("open_" + name, empty ? literal : reenter(pool, order.right_first),
            true);
      store("fixed_open_" + name,
            empty ? literal : reenter(shorter, order.right_first), true);
    }
    store("parallel", breadth::parallel(pool, literal), true);
  }
  void emit_all() const {
    for (size_t i = 0; i < events.size(); ++i)
      std::cout << (i ? " " : "") << events[i];
    for (auto &[name, w] : out)
      emit(name, w);
    std::cout << std::endl;
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 2, "Expected training index");
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  Data data(argv[1]);
  auto literal = Literal(data).ask({}).largest;
  Request q;
  while (q.read()) {
    require(q.known.empty(), "Use only blank requests");
    std::vector<Proposal> rows;
    for (auto &s : align(data, q.prompt))
      rows.emplace_back(data, q.prompt, s);
    Panel result;
    result.compare(filter(rows, raw, {}, Filter::all), literal, "_raw");
    result.compare(filter(rows, less, {}, Filter::all), literal, "");
    result.emit_all();
  }
  require(std::cin.eof(), "Input error");
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
