// All control scores are recorded before the chosen comparison groups exist.
#include "align.hpp"
using namespace articles;
namespace {
struct Record {
  Id j, i;
  std::array<Id, 3> shared{};
  uint8_t total = 0, caps = 0, numbers = 0, prefix = 0, length = 0, visible = 0,
          words = 0, pairs = 0, rarity = 0, shift = 0, reflected = 0,
          adjacent = 0;
  uint16_t order = 0, near = 0, signed_near = 0, reverse_near = 0;

  Record(Id query, Id target, const Row &a, const Row &b, const Features &f,
         std::span<const Id> position, Id kept)
      : j(query), i(target) {
    Displacements d(a, b, position);
    total = d.common;
    caps = d.caps;
    numbers = d.digits;
    prefix = d.leading;
    length = a.size();
    visible = kept;
    words = f.words;
    pairs = f.adjacent;
    rarity = f.greatest();
    shift = d.forward;
    reflected = d.backward;
    std::array<At, width> keys;
    Id found = 0;
    for (auto t : a.first) {
      Id y = position[t.value & form];
      if (y == none)
        continue;
      shared[y / 32] |= Id{1} << (y % 32);
      for (Id k = 0; k < found; ++k) {
        int dy = int(y) - int(keys[k].value);
        int dx = int(t.at) - int(keys[k].at);
        order += dy > 0;
        near += dx <= 4 && dy > 0 && dy <= 4;
        signed_near += dx <= 4 && dx == dy;
        reverse_near += dx <= 4 && dx == -dy;
        adjacent += dx == 1 && dy == 1;
      }
      keys[found++] = {y, t.at};
    }
    require(found == total, "First position count mismatch");
  }
};
static_assert(sizeof(Record) == 40 && width == 96);
void run(const Path &folder, const Path &active, const Path &out, bool hidden) {
  Rows a(folder / "en", hidden), b(folder / "simple", hidden);
  std::vector<uint8_t> mask(b.size()), lengths(a.size());
  std::ifstream file(active, std::ios::binary);
  require(bool(file.read(reinterpret_cast<char *>(mask.data()), b.size())) &&
              file.peek() == EOF,
          "Unexpected active row count");
  std::ofstream dest(out / (hidden ? "hidden" : "visible"), std::ios::binary);
  dest.exceptions(std::ios::badbit | std::ios::failbit);
  for (Id i = 0; i < a.size(); ++i)
    for (auto w : a[i].text)
      lengths[i] += bool(w);
  std::vector<Id> position(std::max(a.vocabulary, b.vocabulary) + 1, none),
      offered;
  std::vector<Features> counts(a.size());
  Origins origins(a, b);
  for (Id j = 0; j < b.size(); ++j) {
    if (!mask[j])
      continue;
    offered.clear();
    for (auto t : b[j].first)
      position[t.value & form] = t.at;
    origins.collect(j, counts, [&](Id i) { offered.push_back(i); });
    for (Id i : offered) {
      Record r(j, i, a[i], b[j], counts[i], position, lengths[i]);
      dest.write(reinterpret_cast<const char *>(&r), sizeof(r));
      counts[i] = {};
    }
    for (auto t : b[j].first)
      position[t.value & form] = none;
  }
  dest.close();
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 4, "Expected public paragraphs, mask and destination");
  for (bool hidden : {false, true})
    run(argv[1], argv[2], argv[3], hidden);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
