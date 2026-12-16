#pragma once
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <climits>
#include <iostream>
#include <memory>
#include <numeric>
#include <optional>

#include <stdexcept>
#include <string>
#include <vector>

namespace gcd_search {
using namespace std;
struct Question {
  int p, a, b, scale; // scale * |P-A| ? |P-B|, scale is 1 or 2
  bool operator==(const Question &) const = default;
  bool involves(int i) const { return p == i || a == i || b == i; }
};

struct Decision {
  Question q;
  int sign;
}; // -1,0,+1

// Ordinary alternatives can be swapped for free by permuting the branches.
// The orientations of the half-distance question are distinct.
inline vector<Question> questions(int n) {
  vector<Question> out;
  for (int p = 0; p < n; p++)
    for (int a = 0; a < n; a++)
      for (int b = 0; b < n; b++)
        if (p != a && p != b && a != b) {
          if (a < b)
            out.push_back({p, a, b, 1});
          out.push_back({p, a, b, 2});
        }
  return out;
}
struct Placement {
  int role; // current stock for a creation, an existing helper for a Change
  vector<Decision> spec;
  int work(int stock) const { return (role == stock) + int(spec.size()); }
};

// Enumerate sets, since repetitions cannot help and placements are atomic.
// A constraint on survivors alone is redundant if legal and unusable otherwise.
template <class F> bool placements(int stock, int budget, int imposed, int creations, F visit) {
  for (int role = stock; role >= 3; --role) {
    bool fresh = role == stock;
    if (fresh && !creations)
      continue;
    auto qs = questions(stock + fresh);
    erase_if(qs, [&](auto q) { return !q.involves(role); });
    Placement p{role, {}};
    auto generate = [&](auto &&self, int at, int left) -> bool {
      if (left == 0)
        return visit(p);
      for (int i = at; i <= int(qs.size()) - left; ++i)
        for (auto sign : {0, -1, 1}) {
          p.spec.push_back({qs[i], sign});
          if (self(self, i + 1, left - 1))
            return true;
          p.spec.pop_back();
        }
      return false;
    };
    for (int k = 1 - fresh; k <= min({int(qs.size()), budget - fresh, imposed}); ++k)
      if (generate(generate, 0, k))
        return true;
  }
  return false;
}

struct Input {
  int numerator, denominator;
};
inline vector<Input> targets(int n) {
  vector<Input> out;
  for (int b = 2; b <= n; ++b)
    for (int a = 1; a < b; ++a)
      if (gcd(a, b) == 1)
        out.push_back({a, b});
  return out;
}

struct Node;
using Plan = shared_ptr<const Node>;
struct Node {
  enum Kind { Resume, Report, Read, Place } kind;
  int a = 0, b = 0;
  vector<Question> batch;
  Placement move{-1, {}};
  vector<Plan> next;
  explicit Node(Kind k) : kind(k) {}
};
inline Plan resume() {
  return make_shared<Node>(Node::Resume);
}
inline Plan report(int a, int b) {
  auto n = make_shared<Node>(Node::Report);
  n->a = a;
  n->b = b;
  return n;
}
inline Plan read_batch(vector<Question> batch, vector<Plan> kids) {
  auto n = make_shared<Node>(Node::Read);
  n->batch = std::move(batch);
  n->next = std::move(kids);
  return n;
}
inline Plan place(Placement p, Plan child) {
  auto n = make_shared<Node>(Node::Place);
  n->move = std::move(p);
  n->next = {child};
  return n;
}
inline string name(int i) {
  return i < 3 ? string(1, "AXB"[i]) : "Y" + to_string(i - 2);
}
inline string show(Question q) {
  return string(q.scale == 1 ? "" : "2*") + name(q.p) + name(q.a) + " ? " + name(q.p) +
         name(q.b);
}
inline string signs(int i, int k) {
  string s(k, ' ');
  while (k > 0) {
    s[--k] = "<=>"[i % 3];
    i /= 3;
  }
  return s;
}
inline void print(const Plan &p, ostream &out, int stock = 3, string indent = "") {
  switch (p->kind) {
  case Node::Resume:
    out << "Euclid(A,X,B) with vacancy checks\n";
    break;
  case Node::Report:
    out << "return " << name(p->a) << name(p->b) << "\n";
    break;
  case Node::Place: {
    auto &m = p->move;
    bool fresh = m.role == stock;
    out << (fresh ? "create " : "change ") << name(m.role);
    for (auto d : m.spec) {
      auto s = show(d.q);
      s[s.find('?')] = "<=>"[d.sign + 1];
      out << "  " << s;
    }
    out << "\n" << indent;
    print(p->next[0], out, stock + fresh, indent);
    break;
  }
  case Node::Read:
    out << (p->batch.size() > 1 ? "parallel" : "read");
    for (auto q : p->batch)
      out << "  [" << show(q) << "]";
    out << "\n";
    for (int i = 0; i < int(p->next.size()); ++i) {
      out << indent << "  " << signs(i, p->batch.size()) << "  ";
      print(p->next[i], out, stock, indent + "    ");
    }
    break;
  }
}
struct Interrupted : runtime_error {
  using runtime_error::runtime_error;
};
struct Control {
  using Clock = chrono::steady_clock;
  Clock::time_point deadline = Clock::time_point::max();
  atomic<bool> stop{false};
  atomic<unsigned long> queries{0}, nodes{0};
  void poll() const {
    if (stop || Clock::now() >= deadline)
      throw Interrupted("search interrupted");
  }
};
} // namespace gcd_search
