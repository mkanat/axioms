// Types shared by the independent checks.
// rebuild.py checks these integer and character streams against the lead text.
#pragma once
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <span>
#include <stdexcept>
#include <string>
#include <vector>

using namespace std;
using Row = span<const int>;
using Key = array<int, 5>;
struct Site {
  int r, q, w, h;
  bool operator==(const Site &) const = default;
};
struct Frame {
  Key key;
  int offset, n, repeated;
};
static_assert(sizeof(Site) == 16);

template <class T> vector<T> load_file(const string &path) {
  ifstream s(path, ios::binary | ios::ate);
  streamoff size = s.tellg();
  if (size < 0 || (size_t)size % sizeof(T))
    throw runtime_error("Invalid file " + path);
  vector<T> v(size / sizeof(T));
  s.seekg(0);
  if (!s.read((char *)v.data(), size))
    throw runtime_error("Truncated file " + path);
  return v;
}

struct Ledger {
  vector<int> words, starts;
  vector<Site> sites;
  vector<Frame> frames;
  Ledger(const string &raw, const string &out)
      : words(load_file<int>(raw + "/index/text")),
        starts(load_file<int>(raw + "/index/starts")),
        sites(load_file<Site>(out + "/sites")) {
    ifstream in(out + "/frames");
    int total = 0;
    Frame f;
    while (in >> f.key[0]) {
      for (int i = 1; i < 5; i++)
        in >> f.key[i];
      if (!(in >> f.offset >> f.n >> f.repeated) || f.offset != total ||
          f.n < f.repeated || f.repeated < 3 ||
          (!frames.empty() && f.key <= frames.back().key))
        throw runtime_error("Invalid frame order, support or offset");
      total += f.n;
      frames.push_back(f);
    }
    if (!in.eof() || (int)sites.size() != total || starts.size() < 2 ||
        starts.back() != (int)words.size())
      throw runtime_error("Inconsistent input lengths");
  }
  int length(int page) const { return starts[page + 1] - starts[page] - 1; }
  Row row(int page) const {
    return Row(words.data() + starts[page], length(page));
  }
  Key x(int page, int w) const {
    Key key = {};
    copy_n(words.begin() + starts[page], w, key.begin());
    return key;
  }
};

// Classify successful witnesses by both distinct pages and distinct X.
// A set of observations covered by a single page and a single value
// cannot supply three mutually distinct pairs even if both counts pass.
struct Support {
  int n = 0, npage = 0, ntype = 0;
  array<int, 3> pages;
  array<Key, 3> values;
  int outside_page = -1;
  Key outside_value = {};
  bool varied_pages = false, varied_values = false;
  void add(int page, Key x) {
    n++;
    if (npage < 3 && find(pages.begin(), pages.begin() + npage, page) ==
                         pages.begin() + npage)
      pages[npage++] = page;
    if (ntype < 3 && find(values.begin(), values.begin() + ntype, x) ==
                         values.begin() + ntype)
      values[ntype++] = x;
    if (x != values[0]) {
      if (outside_page == -1)
        outside_page = page;
      if (page != outside_page)
        varied_pages = true;
    }
    if (page != pages[0]) {
      if (!outside_value[0])
        outside_value = x;
      if (x != outside_value)
        varied_values = true;
    }
  }
  bool enough() const { return npage == 3 && ntype == 3; }
  bool marginal_only() const {
    return enough() && (!varied_pages || !varied_values);
  }
};
