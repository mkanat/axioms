# One Collection question can save a question

For five Entities the exact worst-case cost of discovering every individual
Similarity answer is **21 individual questions, or 20 questions if we may
compare disjoint differences**. One such comparison per run suffices. It can be
asked with three simple pairs. Even arbitrary nesting cannot improve on 20.

The extra comparison can concern two differences that the individual answer
sheet never compares directly. Learning it can help settle the questions we do
care about. The strategy is free to choose that comparison after seeing earlier
answers.

## Why the lower bound survives arbitrary nesting

The $10!$ strict Orderings of the differences yield 542,880 distinct individual
answer sheets. Every Ordering holds on an open set of squared distances near a
regular simplex. Fix any proposed finite decision tree. Every Collection
comparison is linear in the squared distances, after squaring the two distances
between marks. Within each open set choose an input off the finitely many
nontrivial tie hyperplanes of the tree. Each question on these inputs is binary
or constant. Since $542{,}880>2^{19}$, nineteen questions cannot suffice.

## Checking the other bounds

[The verifier](adaptive_five.cpp) enumerates the strict Orderings and groups
them by their 30 individual answers. For each sheet it records both possible
outcomes separately for each of the 15 disjoint comparisons. This is enough
because the strategy uses at most one disjoint comparison along any path.

A search state contains all sheets compatible with the earlier answers. For each
permitted question the search builds the two subsets that could survive. A
disjoint comparison can send a sheet to **both** children. After such a
comparison only the individual answers matter. Each question works exactly when
both children can be solved with one fewer question.

With $d$ questions left, more than $2^d$ sheets is impossible. At most $d+1$
sheets is easy. Each nonconstant individual question eliminates at least one
sheet, and there is always one while two sheets differ. We try more balanced
splits first. A split leaving a child with every sheet can be skipped. The
strategy for that child would already solve the original state on its own.

Two shortcuts make the impossibility check faster.

- For individual questions alone, if a sheet differs from another on just one
  question, that question must be asked on the path for that sheet. While its
  answer varies in the current state, both sheets survive together because all
  earlier answers agree. If more than $d$ such questions remain for any sheet,
  this state is impossible. If exactly $d$ remain, the next question must be one
  of them.
- The set of individual answers common to all surviving sheets determines the
  state together with any earlier disjoint answer. Every supplied individual
  answer is among those common answers. We cache failures using this
  information, the remaining budget and which questions are allowed. For the
  individual-only search we also identify states differing only by relabeling
  the five Entities or reversing every comparison.

Equalities cause no extra cost. Break ties consistently by a fixed order of the
ten difference labels for purposes of choosing the next question. Keep the real
answers. Every required comparison unasked by the end must be implied by a
directed path of comparisons asked. Otherwise two strict Orderings extending the
answers could disagree on it. Along such a path the actual differences are
nondecreasing, so the endpoints tie exactly when every step tied.

From the repository root run

```sh
g++ -std=c++20 -O3 -march=native ai/inference/collections/support/adaptive_five.cpp -o /tmp/adaptive-five
/tmp/adaptive-five
```

Expected output

```text
542880 strict individual sheets
20 individual questions fail
21 individual questions suffice
20 suffice with one disjoint comparison allowed
```
