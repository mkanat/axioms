// D = U(initial) + h - U(final), using both T and J in each width U.
// The U at a later position is available to scoring only.
#pragma once
#include "reach.hpp"
namespace chains::retain {
struct Counts {
  Id hits = 0, kept = 0, one = 0, several = 0, inside = 0, empty = 0,
     outside = 0, outside_kept = 0, outside_one = 0;
  void add(Id width, Id lost, bool escaped) {
    ++hits;
    empty += !width;
    outside += escaped;
    if (!lost) {
      ++kept;
      outside_kept += escaped;
    } else if (lost > width)
      ++inside;
    else if (lost == 1) {
      ++one;
      outside_one += escaped;
    } else
      ++several;
  }
};

struct Study {
  static constexpr Id size =
      modes + adaptive::alternatives + reach::families.size();
  std::array<std::array<Counts, targets.size()>, size> counts{};
  std::vector<Id> width;
  std::ofstream sample;
  Id n, varying, groups;
  Study(Id fixed, const adaptive::Study &a, const reach::Study &b,
        const Path &out)
      : sample(dest(out, "width_sample")), n(fixed), varying(a.n),
        groups(b.total) {
    sample << "number\ttraining\tarticle\n";
  }
  void add(const Observation &o, Id t, Id j, bool audit) {
    Id u = std::max(t, j);
    if (!o.cut)
      width.clear();
    if (!width.empty() && u > width.back() + 1)
      throw std::runtime_error("Projection failed in article evidence");
    width.push_back(u);
    if (audit)
      sample << o.number << '\t' << t << '\t' << j << '\n';
  }
  void row(const std::vector<Runs> &fixed, const adaptive::Study &a,
           const reach::Study &b) {
    for (Id i = 0; i < width.size(); ++i) {
      Id u = width[i], direct = b.sites[i][0][reach::any].real;
      Id column = fixed[i][mode(article, 1, 0)].real;
      if (width[i + column] != u + column ||
          width[i + direct] + 1 < u + direct || (direct && !u))
        throw std::runtime_error("Article path lost too much initial evidence");
      auto take = [&](Id j, Id length) {
        for (Id t = 0; t < targets.size() && targets[t] <= length; ++t) {
          Id h = targets[t];
          counts[j][t].add(u, u + h - width[i + h], h > direct);
        }
      };
      for (Id j = 0; j < n; ++j)
        take(j, fixed[i][j].real);
      for (Id j = 0; j < varying; ++j)
        take(n + j, a.changed[i][j].real);
      for (Id j = 0; j < groups; ++j)
        take(n + varying + j, b.sites[i][j][reach::any].real);
    }
  }
  std::string name(Id j) {
    if (j < n)
      return title(j);
    if (j < n + varying)
      return adaptive::label(j - n);
    return std::string(names[reach::families[j - n - varying]]) + "_possible";
  }
  void publish(const Path &out) {
    sample.close();
    auto data = dest(out, "retain");
    data << "writer\th\thits\tkept\tone\tseveral\tinside\tempty\toutside\toutsi"
            "de_kept\toutside_one\n";
    for (Id j = 0; j < n + varying + groups; ++j)
      for (Id t = 0; t < targets.size(); ++t) {
        auto &x = counts[j][t];
        data << name(j) << '\t' << targets[t];
        for (Id value : {x.hits, x.kept, x.one, x.several, x.inside, x.empty,
                         x.outside, x.outside_kept, x.outside_one})
          data << '\t' << value;
        data << '\n';
      }
  }
};
} // namespace chains::retain
