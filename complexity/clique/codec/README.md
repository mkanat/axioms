# Encoding graphs up to a permutation

[The paper](../unlabeled_graphs.md) gives the proofs for both directions. This
is a reference implementation using integer arithmetic and the Python standard
library. Both endpoints know the number $n$ of vertices. A graph is a tuple of
$n$ integers. Bit $j$ of entry $i$ is the adjacency of vertices $i$ and $j$. The
matrix must be symmetric with zero diagonal.

## Two directions

- `compress(G)` produces a digit and the permutation witnessing reconstruction.
  Send only `digit.value`, written in `(codes(n) - 1).bit_length()` bits.
  `decompress(n, digit.value)` gives a graph isomorphic to the original. The
  witness is for testing and is never needed to decode. Some integers in the
  allocated range are unused and can raise `ValueError` on decoding.
- `send(n, i)` represents $0\le i<$ `messages(n)` by a graph. Renumber its
  vertices any way you like. `receive(G)` still recovers $i$. The guaranteed
  number of arbitrary message bits is `messages(n).bit_length() - 1`.

Try this in Python 3.12 or later from the repository root.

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

The checks establish numeric capacity bounds at these four sizes. The
construction gives a worst-case guarantee. Its encoder may send different codes
for two isomorphic copies of an input.
