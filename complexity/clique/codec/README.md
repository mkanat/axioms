# Encoding graphs up to a permutation

These are reference implementations for [walk parities](../hundred_vertices.md),
[adaptive probes](../adaptive_graphs.md) and
[the large-size code](../unlabeled_graphs.md). They use integer arithmetic and
the Python standard library. Run the examples from the repository root with
Python 3.12 or later. Both endpoints know the number $n$ of vertices. A graph is
a tuple of $n$ integers. Bit $j$ of entry $i$ is the adjacency of vertices $i$
and $j$. The matrix must be symmetric with zero diagonal.

## Both exact lengths at 100 vertices

[The message encoder](walks.py) carries 4,425 arbitrary bits through every
renaming. [The storage encoder](storage.py) covers all graphs in 4,426 bits.
Both endpoints use the same size and walk length. The storage endpoints also
agree on the anchor count. The default parameters are 100, 16 and 9.

```python
from complexity.clique.codec.matrix import permute
from complexity.clique.codec.storage import Storage
from complexity.clique.codec.walks import count, receive, send

message = (1 << 4425) - 1
assert count(100, 16) > message
g = send(100, 16, message)
shuffled = permute(g, tuple(reversed(range(100))))
assert receive(shuffled, 16) == message

book = Storage()
assert (book.size - 1).bit_length() == 4426
digit, witness = book.save(shuffled)
assert book.load(digit.value) == permute(shuffled, witness)
```

Only `digit.value` in exactly 4,426 bits needs to travel. The witness checks the
reconstruction locally. Replace `shuffled` by any other valid 100-vertex graph
in the storage example. Some integers outside the encoder's image can raise
`ValueError` on decoding.

```sh
python3 -m complexity.clique.codec.check_walks
python3 -m complexity.clique.codec.check_storage
python3 -m complexity.clique.codec.shuffle
```

- [check_walks.py](check_walks.py) tests the counts at partial splits and
  certifies the optimal message length for each size 43 through 999. The sweep
  uses `k = (n + 1) // 3` and also checks the parameters above.
- [check_storage.py](check_storage.py) recomputes the storage range exactly. It
  checks all small graphs, forces early dependencies and tests cases in which
  the singleton vertices alone lose rank. The program uses
  [distinct.py](distinct.py) for these vertices, [histogram.py](histogram.py)
  for repeated labels and [anchors.py](anchors.py) for early stops.
- [shuffle.py](shuffle.py) runs [hundred.py](hundred.py) in fresh processes. The
  three modes of [UOJ 679](https://uoj.ac/problem/679) are `N` for the message
  length, `A` for a bit string on the next line and `B` for the edge count
  followed by that many one-based pairs.

## Adaptive probes

The [adaptive code](../adaptive_graphs.md) attains both fixed lengths at every
size from 28 to 999. The larger-size interval below starts at 1,000.

```python
from complexity.clique.codec import probe_storage, untie
from complexity.clique.codec.matrix import permute

n = 28
k = untie.length(n)
message = (1 << 280) - 1
g = untie.send(n, k, message)
renamed = permute(g, tuple(reversed(range(n))))
assert untie.receive(renamed, k) == message

code, witness = probe_storage.save(renamed)
assert (code.size - 1).bit_length() == 281
assert probe_storage.load(n, code.value) == permute(renamed, witness)
```

[untie.py](untie.py) stops when the labels become distinct. For storage,
[probes.py](probes.py) replaces a dependent walk column by an indicator whenever
possible. [probe_storage.py](probe_storage.py) handles early stops by
recursively storing the graph on nonpivots. [probe_sets.py](probe_sets.py) and
[probe_masks.py](probe_masks.py) rank the labels of the full tables.

```sh
python3 -m complexity.clique.codec.check_probes
```

[This check](check_probes.py) evaluates both sizes with integers at each vertex
count, checks the history count against the Gaussian binomial product and
exercises early stops, rank losses and additional probes. As with the other
storage algorithms, send only the value of the code. The witness records the
order for local testing.

## The first symmetry correction

[The symmetry paper](../graph_symmetry.md) gives a stronger asymptotic estimate
for both tasks. The code uses exact arithmetic throughout. It counts positions
in a very large interval. A typical round trip at 40 vertices can already take
several seconds.

```python
from complexity.clique.codec import symmetry_path
from complexity.clique.codec.matrix import permute
from complexity.clique.codec.symmetry_storage import Book

n = 40
message = symmetry_path.count(n) // 2
g = symmetry_path.send(n, message)
shuffled = permute(g, tuple(reversed(range(n))))
assert symmetry_path.receive(shuffled) == message

code = Book(n)
digit, order = code.save(shuffled)
assert code.load(digit.value) == permute(shuffled, order)
```

[Fixed-point sums](symmetry.py) and the [terminal orbits](tied_rows.py) are
shared. [The message code](symmetry_path.py) subtracts
[reserves for excluded paths](symmetry_tail.py).
[The storage code](symmetry_storage.py) adds separate ranges for those paths. It
uses [a common-parity code](parity_graphs.py) and
[a two-class code](two_classes.py) with
[XOR-constrained multisets](xor_multisets.py).

```sh
python3 -m complexity.clique.codec.check_parity
python3 -m complexity.clique.codec.check_symmetry
```

Add `--slow` to [check_parity](check_parity.py) to exercise a complete
nonconstant [weighted walk](weighted_walks.py), including the
[fourth moment](degree_weights.py) and [joint degree counts](joint_degrees.py).
Add `--prices` to [check_symmetry](check_symmetry.py) to compute integer bounds
at eight selected sizes through 400 vertices. That option computes total ranges
without enumerating the graphs. Both optional checks can take minutes.

## The asymptotic algorithms

- `compress(G)` produces a digit and the permutation witnessing reconstruction.
  Send only `digit.value`, written in `(codes(n) - 1).bit_length()` bits.
  `decompress(n, digit.value)` gives a graph isomorphic to the original. The
  witness is for testing and is never needed to decode. Some integers in the
  allocated range are unused and can raise `ValueError` on decoding.
- `send(n, i)` represents $0\le i<$ `messages(n)` by a graph. Renumber its
  vertices any way you like. `receive(G)` still recovers $i$. The guaranteed
  number of arbitrary message bits is `messages(n).bit_length() - 1`.

This example uses the large-size construction.

```python
from complexity.clique.codec.codec import (
    codes,
    compress,
    decompress,
    messages,
    receive,
    send,
)
from complexity.clique.codec.matrix import permute

g = (0b110, 0b001, 0b001)
digit, witness = compress(g)
assert decompress(3, digit.value) == permute(g, witness)

n = 512
assert messages(n) > 100
g = send(n, 100)
assert receive(permute(g, tuple(reversed(range(n))))) == 100
```

The parameters are chosen for the worst-case asymptotic bound. Below 256
vertices the graph code just uses the upper triangle, and the message code
admits only zero. The reported counts always include those conventions. This
implementation aims for reproducibility. Run times increase with the number of
vertices and with the sizes of the color classes.

## How it works

1. [palette.py](palette.py) counts the possible refinements of a partition by
   successive parity vectors, charging for missing colors in the message
   direction.
2. [matrix.py](matrix.py) sets aside independent edge positions on which a
   linear system can recover those vectors.
3. [profiles.py](profiles.py) ranks the sorted neighborhood counts by Newton's
   identities. [regular.py](regular.py) uses them in five groups and
   [exceptional.py](exceptional.py) handles the first failed refinement.
4. [codec.py](codec.py) assigns disjoint integer intervals and implements both
   maps. [digits.py](digits.py) provides mixed radix and subset ranks.

## Reproduce the checks

```sh
python3 -m complexity.clique.codec.check
python3 -m complexity.clique.codec.check --slow
python3 -m complexity.clique.codec.bounds --end 100000000
```

[The tests](check.py) check exact interval counts independently of round trips.
They exercise both endpoints of code intervals, force failure on each of the
eight levels, handle ties in the profile order, and compare the palette
calculation with enumeration of small graphs. The longer run includes
transmission after a random permutation at 1,024, 2,048 and 2,689 vertices.
[The interval check](bounds.py) verifies optimal whole-bit lengths at every size
from 1,000 through 100,000,000. It rounds integer bounds outward and never
constructs the graphs in that sweep.

| Vertices | Graph bits | Message bits |
| -------: | ---------: | -----------: |
|    1,000 |    490,971 |      490,970 |
|    1,024 |    515,007 |      515,006 |
|    1,536 |  1,164,831 |    1,164,830 |
|    2,048 |  2,076,548 |    2,076,547 |
|    2,689 |  3,587,254 |    3,587,253 |

The checks establish numeric capacity bounds at the stated interval. The
construction gives a worst-case guarantee. Its encoder may send different codes
for two isomorphic copies of an input.
