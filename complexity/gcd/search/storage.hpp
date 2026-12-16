#pragma once
#include "limits.hpp"
#include <filesystem>
#include <fstream>
#include <mutex>
#include <set>
#include <sstream>
#include <unistd.h>

namespace gcd_search {
inline void write_plan(ostream &out, const Plan &p) {
  auto question = [&](Question q) {
    out << " " << q.p << " " << q.a << " " << q.b << " " << q.scale;
  };
  switch (p->kind) {
  case Node::Resume:
    out << "E";
    break;
  case Node::Report:
    out << "G " << p->a << " " << p->b;
    break;
  case Node::Read:
    out << "R " << p->batch.size();
    for (auto q : p->batch)
      question(q);
    break;
  case Node::Place:
    out << "P " << p->move.role << " " << p->move.spec.size();
    for (auto d : p->move.spec) {
      question(d.q);
      out << " " << d.sign;
    }
    break;
  }
  out << "\n";
  for (auto &child : p->next)
    write_plan(out, child);
}
inline void save_plan(const string &path, int n, const Plan &p) {
  string temp = path + ".tmp." + to_string(getpid());
  ofstream out(temp);
  out.exceptions(ios::failbit | ios::badbit);
  out << "gcd-tree-1 " << n << "\n";
  write_plan(out, p);
  out.close();
  filesystem::rename(temp, path);
}
inline Plan parse_plan(istream &in, int stock = 3, int depth = 0) {
  auto require = [](bool ok) {
    if (!ok)
      throw invalid_argument("invalid plan");
  };
  auto number = [&]() {
    int x;
    require(bool(in >> x));
    return x;
  };
  auto question = [&](int s) {
    Question q{number(), number(), number(), number()};
    require(min({q.p, q.a, q.b}) >= 0 && max({q.p, q.a, q.b}) < s && q.p != q.a && q.p != q.b &&
            q.a != q.b && (q.scale == 1 || q.scale == 2));
    return q;
  };
  char tag;
  require(depth <= 4096 && bool(in >> tag));
  if (tag == 'E')
    return resume();
  if (tag == 'G') {
    int a = number(), b = number();
    require(0 <= a && a < b && b < stock);
    return report(a, b);
  }
  if (tag == 'P') {
    int role = number(), k = number(), count = stock + (role == stock);
    require(role >= 3 && role <= stock && k >= (role < stock));
    Placement p{role, {}};
    for (int i = 0; i < k; i++) {
      auto q = question(count);
      int sign = number();
      require(q.involves(role) && -1 <= sign && sign <= 1);
      p.spec.push_back({q, sign});
    }
    return place(p, parse_plan(in, count, depth + 1));
  }
  require(tag == 'R');
  int k = number(), fan = 1;
  require(k >= 1 && k <= 3);
  vector<Question> qs;
  for (int i = 0; i < k; i++) {
    qs.push_back(question(stock));
    fan *= 3;
  }
  vector<Plan> children;
  for (int i = 0; i < fan; i++)
    children.push_back(parse_plan(in, stock, depth + 1));
  return read_batch(qs, children);
}
inline Plan load_plan(const string &path, int n) {
  ifstream in(path);
  string tag;
  int cutoff;
  if (!(in >> tag >> cutoff) || tag != "gcd-tree-1" || n != cutoff)
    throw invalid_argument("missing plan or mismatched cutoff");
  auto p = parse_plan(in);
  if (!(in >> ws).eof())
    throw invalid_argument("trailing data in plan");
  return p;
}

// Append completed negative root IDs only. A partial final line is discarded.
// The exact budget, cutoff and enumeration version identify a search.
class Checkpoint {
  mutex guard;
  bool enabled = false;
  set<string> prior;
  static uint64_t checksum(const string &id) {
    uint64_t x = 14695981039346656037ULL;
    for (unsigned char v : id)
      x = (x ^ v) * 1099511628211ULL;
    return x;
  }
  ofstream stream;
  uint64_t completed = 0;
  Control::Clock::time_point next;

public:
  Checkpoint(const string &dir, int n, Limits b) {
    next = Control::Clock::now() + chrono::seconds(30);
    if (dir.empty())
      return;
    enabled = true;
    filesystem::create_directories(dir);
    string path = dir + "/v5-" + to_string(n) + "-" + to_string(b.w) + "-" + to_string(b.r) +
                  "-" + to_string(b.f) + "-" + to_string(b.c) + ".done";
    ifstream in(path);
    string line;
    uintmax_t bytes = 0;
    while (getline(in, line)) {
      if (in.eof())
        break;
      istringstream row(line);
      string id;
      uint64_t check;
      if (!(row >> id >> check) || check != checksum(id) || !(row >> ws).eof())
        throw runtime_error("invalid checkpoint: " + path);
      prior.insert(id);
      bytes += line.size() + 1;
    }
    if (in.bad())
      throw runtime_error("cannot read checkpoint");
    if (filesystem::exists(path) && filesystem::file_size(path) > bytes)
      filesystem::resize_file(path, bytes);
    stream.exceptions(ios::badbit | ios::failbit);
    stream.open(path, ios::app);
    completed = prior.size();
    if (completed)
      cout << "resuming " << completed << " excluded branches" << endl;
    next = Control::Clock::now() + chrono::seconds(30);
  }
  bool skip(const string &id) const { return prior.contains(id); }
  void exclude(const string &id, Control &ctl) {
    lock_guard lock(guard);
    if (stream.is_open())
      stream << id << " " << checksum(id) << "\n";
    ++completed;
    if ((completed % 128 == 0 || id.find('/') != string::npos) && stream.is_open())
      stream.flush();
    if (Control::Clock::now() >= next) {
      if (stream.is_open())
        stream.flush();
      cout << "progress  " << completed << " excluded branches  " << ctl.nodes << " nodes  "
           << ctl.queries << " checks" << endl;
      next = Control::Clock::now() + chrono::seconds(30);
    }
  }
  bool active() const { return enabled; }
  void finish() {
    if (stream.is_open())
      stream.close();
  }
};
} // namespace gcd_search
