# Checking the Collection Inference Results

[Section 5 of the paper](collection_inference.md#5-how-often-does-this-settle-a-question)
reports two counts and a timing comparison. Both use
[revision ab9829b of the Space AI repository](https://github.com/mkanat/space-ai/tree/ab9829b6d7572313090315448db5c202912fdd04).
Run the following from the root of that checkout with its locked development
dependencies.

## Two ways of checking each answer

The graph follows the order of pairs and matches copies in batches. The
[linear checker](https://github.com/mkanat/space-ai/blob/ab9829b6d7572313090315448db5c202912fdd04/space/test_utils/geometry.py)
asks Z3 for each of the three signs separately. Both use the same
[coefficient expansion](https://github.com/mkanat/space-ai/blob/ab9829b6d7572313090315448db5c202912fdd04/space/core/question.py).
Thus agreement checks the inference after expansion. It would miss an error
common to both expansions.

Each run builds the cases outside the timed region. For each case the graph
starts empty and takes in all four premises. The linear checker builds a new
solver and adds the premises once for its three sign checks. We discard one
warm-up batch per method and take the median wall time of the next five. We used
CPython 3.15.0rc3, Z3 5.5.0 and an AMD Ryzen 9 9950X. Timings include the Python
interface and solver setup. They will vary by machine.

The word example loads one Universe and reuses it across questions. We select
the first group from the
[individual orderings test](https://github.com/mkanat/space-ai/blob/ab9829b6d7572313090315448db5c202912fdd04/space/words_test.py),
retaining all decisions in the file. We count a question once, ignoring the
order of each pair and the order of the alternatives. The order of the input
names determines which pair we call first.

```sh
uv run --locked python - <<'PY'
import collections
import itertools
import statistics
import time

from space import words
from space.core.concepts import Collection, Entity, Similarity
from space.core.graph.comparison_graph import ComparisonGraph
from space.core.question import Question
from space.test_utils import geometry


def questions(points):
    for a, b, c, d, e in itertools.permutations(range(len(points)), 5):
        if b < c and d < e and b < d:
            yield Question(
                points[a],
                Collection(points[b], points[c]),
                Collection(points[d], points[e]),
            )


def infer(record, question):
    graph = ComparisonGraph([])
    for fact in record:
        graph.add(fact)
    answer = graph.forced(question)
    return tuple(Similarity) if answer is None else (answer,)


def measure(method):
    times = []
    for i in range(6):
        start = time.perf_counter()
        results = [method(record, q) for record, q in cases]
        if i:
            times.append(time.perf_counter() - start)
    print(method.__name__, statistics.median(times))
    return results


points = [Entity(name) for name in "ABCDE"]
a, b, c, d, e = points
given = [Question(a, b, d), Question(a, c, e),
         Question(d, e, b), Question(b, d, c)]
cases = []
for answers in itertools.product(Similarity, repeat=4):
    record = [q.with_answer(s) for q, s in zip(given, answers, strict=True)]
    cases.extend((record, q) for q in questions(points))
results = measure(infer)
other = measure(geometry.possible)
print(len(results), sum(x != y for x, y in zip(results, other, strict=True)))
print(collections.Counter(results))

universe, labels = words.load()
names = "cat kitten lion dog puppy wolf man woman car truck bus bicycle"
sample = [labels[name] for name in names.split()]
print(collections.Counter(universe.forced(q) for q in questions(sample)))

cat, dog, puppy, man, woman = [
    labels[name] for name in ("cat", "dog", "puppy", "man", "woman")
]
for x, y in itertools.product((dog, puppy), (man, woman)):
    print(x.symbol, y.symbol, universe.forced(Question(cat, x, y)))
q = Question(cat, Collection(dog, puppy), Collection(man, woman))
print("Pairs", universe.forced(q))
PY
```

For the four-premise records the disagreement count is zero. The counts for
first, second, tie and open are 15, 15, 1 and 1,184. For the word questions they
are 5,113, 3,299, 168 and 3,300. The four individual comparisons at cat all
return `FIRST`. The question about pairs returns `None`.

## Which arguments has Lean checked?

The following files prove parts of the argument.

- [Question](https://github.com/mkanat/space-ai/blob/ab9829b6d7572313090315448db5c202912fdd04/space/core/question.lean)
  proves the squared distance expansion in `distance_sum`.
- [Matching](https://github.com/mkanat/space-ai/blob/ab9829b6d7572313090315448db5c202912fdd04/space/core/graph/matching.lean)
  proves the criterion for ordered sums in `matching_iff`, the strict conclusion
  in `one_way` and the attainable tie in `unmatched_tie`.
- [Geometry](https://github.com/mkanat/space-ai/blob/ab9829b6d7572313090315448db5c202912fdd04/space/test_utils/geometry.lean)
  proves that a common shift cancels in `balanced` and constructs a Euclidean
  drawing in `shifted`. That construction uses explicit axes. Section 3.3 of the
  paper gives a Gram matrix proof.

The passage from the individual lemmas to Theorem 1 is a written proof. The Lean
files do not verify the Python implementation. To check the Lean results and run
the Space tests in the same checkout, use

```sh
bazelisk test //space/...
```
