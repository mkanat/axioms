// Publish promising secondary interventions chosen after development.
// No targets, overlap screens or later paragraphs enter the exchange files.
#include "restrict.hpp"
#include "slot.hpp"
using namespace history;

struct Changes {
  prose::Binary out;
  Id count = 0;
  Changes(const Files &f, std::string name) : out(f.path(name)) {}
  void emit(Id n, Tail after) {
    out.add(prose::Written{n, after});
    ++count;
  }
  void close() { out.close(); }
};

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  Files f(argv[1], argv[2], argv[3], argv[4]);
  File<Id> original(f.index() / "text"), mobility(f.source("mobility"));
  File<Reply> one(f.table("literal", "one"));
  File<Slot> slots(f.source("slots"));
  File<Filter> choices(f.source("filters"));
  Input in(f);
  require(in.tokens() == one.size() && in.tokens() == mobility.size(),
          "Incomplete inputs");
  auto train = original.view();
  Changes earlier(f, "E-rest"), joint(f, "J-rest"), rare(f, "E-rare"),
      all_rare(f, "E-top"), phrase(f, "J-phrase");
  Id row = 0;
  for (auto &s : slots.view()) {
    if ((s.source != Joint && s.source != Earlier) || s.occurrences < 2 ||
        !(mobility[s.number] & (1u << (10 + s.position))))
      continue;
    while (s.number + row + 2 >= in.stop(row))
      ++row;
    Id p = s.number + row + 2;
    require(s.donor <= p && (s.source != Earlier || s.donor < in.first(row)),
            "Invalid position for article replacement");
    auto reply = one[s.number].answer(train, true);
    auto changed = s.put(reply, in.text.first(p + 1), s.donor);
    (s.source == Earlier ? earlier : joint).emit(s.number, changed);
  }
  for (auto &c : choices.view()) {
    if (c.method != RareETop && c.method != PhraseJTop)
      continue;
    auto base = one[c.number].answer(train, true);
    auto answer = read(train, c.origin);
    if (base == answer)
      continue;
    require(c.support == one[c.number].first_votes, "Support changed");
    if (c.method == PhraseJTop) {
      phrase.emit(c.number, answer);
    } else {
      all_rare.emit(c.number, answer);
      if (!c.presence && in.letters[answer[0]] && answer[0] != base[0])
        rare.emit(c.number, answer);
    }
  }
  for (auto *c : {&earlier, &joint, &rare, &all_rare, &phrase})
    c->close();
  std::cerr << "E-rest " << earlier.count << " J-rest " << joint.count
            << " E-rare " << rare.count << " E-top " << all_rare.count
            << " J-phrase " << phrase.count << '\n';
}
