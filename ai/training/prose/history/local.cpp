// No training-tail votes or evaluation outcomes are read here.
#include "origins.hpp"

using namespace history;

struct Foreign {
  struct Page {
    Id words, first;
  };
  std::vector<Page> options;
  File<Id> raw, starts;
  View text;
  Positions prior;
  Id tag = 0, page = 0, threshold = 0, length = 0, row = 0, cursor = 0,
     added = 0;
  Wide too_short = 0;

  explicit Foreign(const Files &f)
      : raw(f.index() / "text"), starts(f.index() / "starts"),
        text(raw.view()) {
    File<Id> pages(f.root / "prose" / "train" / "pages");
    require(starts.size() == pages.size() + 1 &&
                starts[pages.size()] == raw.size(),
            "Invalid training rows");
    for (Id i = 0, j; i < pages.size(); i = j) {
      for (j = i + 1; j < pages.size() && pages[i] == pages[j]; ++j) {
      }
      options.push_back({starts[j] - starts[i] - (j - i), i});
    }
    require(!options.empty(), "Need at least one comparison page");
    std::sort(options.begin(), options.end(), [](Page a, Page b) {
      return a.words < b.words || (a.words == b.words && a.first < b.first);
    });
  }

  void reset(Id first_row) {
    prior.seen.clear();
    tag = first_row;
    threshold = 0;
    length = 0;
    page = 0;
  }

  // Choose an unrelated article after seeing the earlier token count alone.
  // Extend its visible prefix within a dyadic band of history sizes.
  Counterpart align(Id n) {
    if (!n)
      return {};
    Id need = std::min(std::bit_ceil(n), options.back().words);
    if (need != threshold) {
      threshold = need;
      auto from = std::lower_bound(options.begin(), options.end(), need,
                                   [](Page a, Id b) { return a.words < b; });
      auto count = options.end() - from;
      page = (from + (mix((Wide(tag) << 32) | need) % count))->first;
      row = page;
      cursor = added = starts[row];
      prior.seen.clear();
      length = 0;
    }
    if (n > threshold) {
      ++too_short;
      n = threshold;
    }
    while (length < n) {
      Id stop = starts[row + 1] - 1;
      Id step = std::min(stop - cursor, n - length);
      length += step;
      cursor += step;
      Id available =
          cursor == stop
              ? stop
              : std::max(starts[row], cursor - std::min(cursor, horizon));
      prior.add(text, added, available, row);
      added = available;
      if (cursor == stop) {
        ++row;
        cursor = added = stop + 1;
      }
    }
    return {page, length};
  }
};

struct Shuffle {
  std::vector<Id> data{0, 0};
  Positions seen;
  void add(View complete, Id start, Id row, Marks letters) {
    require(data.size() == start, "Broken shuffled row");
    std::vector<Id> indices;
    for (Id p = start; p < complete.size(); ++p) {
      Id w = complete[p];
      if (letters[w])
        indices.push_back(p);
      data.push_back(w);
    }
    Wide state = row;
    for (Id i = indices.size(); i > 1; --i) {
      state = mix(state);
      std::swap(data[indices[i - 1]], data[indices[state % i]]);
    }
    seen.add(data, start, complete.size() - 1, row);
  }
};

void run(const Files &f) {
  Input in(f);
  Foreign foreign(f);
  prose::Binary choices(f.path("local"));
  prose::Binary counterparts(f.path("sources"));
  Direct d;
  Shuffle shuffled;
  Id total = 0, earlier = 0;
  for (Id r = 0; r < in.rows(); ++r) {
    Id start = in.first(r);
    if (in.initial(r)) {
      d.reset();
      shuffled.seen.seen.clear();
      foreign.reset(r);
      earlier = 0;
    }
    d.start();
    counterparts.add(foreign.align(earlier));
    // A new token is visible once it becomes a writing request. Only then
    // can it be used as the last position of a same-row historical reply.
    for (Id p = start; p < in.stop(r); ++p) {
      auto visible = in.text.first(p + 1);
      auto prefix = visible.subspan(start);
      require(prefix.back() && prefix.back() < in.letters.size(),
              "Unknown input");
      Local record = d.observe(visible, start, r);
      record.shuffled = d.other(prefix, shuffled.data, shuffled.seen);
      record.foreign = d.other(prefix, foreign.text, foreign.prior);
      choices.add(record);
      ++total;
    }
    // Release the paragraph, with its actual End, after all its answers
    // have been written. No writer uses an answer as the next row's history.
    auto complete = in.text.first(in.stop(r) + 1);
    require(!complete.back() && start < in.stop(r), "Bad row boundary");
    earlier += in.stop(r) - start;
    d.prior.add(complete, start, in.stop(r), r);
    shuffled.add(complete, start, r, in.letters);
    if ((r + 1) % 50000 == 0)
      std::cerr << "Rows " << r + 1 << " cuts " << total << '\n';
  }
  choices.close();
  counterparts.close();
  prose::Binary permutation(f.path("permuted"));
  for (Id x : shuffled.data)
    permutation.add(x);
  permutation.close();
  require(total == in.tokens() && shuffled.data.size() == in.text.size(),
          "Incomplete cut inventory");
  std::cerr << "Rows " << in.rows() << " cuts " << total
            << " truncated controls " << foreign.too_short << '\n';
}

int main(int argc, char **argv) {
  require(argc == 5, "Expected base, split, workspace, destination");
  run(Files(argv[1], argv[2], argv[3], argv[4]));
}
