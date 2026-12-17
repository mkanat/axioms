# A spectral code for CLIQUE

[The paper](../clique_savings.md) gives the worst-case length bound. The code
answers a decision question about an arbitrary simple undirected graph. One
output, the single bit `0`, certifies that the graph has no clique of the
requested size. All other outputs describe an isomorphic graph and the requested
size. Use the [graph storage code](../codec/README.md) if you always need to
recover the graph.

From the repository root, with Python 3.12 or later, run

```bash
python3 -m complexity.clique.spectral.check
```

A graph is a tuple of row masks. Vertex $i$ is adjacent to vertex $j$ if bit $j$
in entry $i$ is one. The checker uses only the Python standard library.

```python
from complexity.clique.spectral.codec import compress, decompress
from complexity.clique.codec.matrix import permute

v = 100
g = tuple((1 << v) - 1 - (1 << i) for i in range(v))
code, permutation = compress(g, 30)
assert len(code) == 2315
assert decompress(code) == (permute(g, permutation), 30)
```

Only `code` is transmitted. Its length includes both sizes and every branch
indicator. The permutation is useful for testing. There are no floating-point
spectral tests or shared numerical tables.

- [witness.py](witness.py) checks strict positive definiteness by integer
  elimination. A failed test yields an integer vector. A zero pivot counts as
  failure so an eigenvalue equal to the cutoff is retained.
- [integer.py](integer.py) stores signs of edges and then the vector that
  predicts their probabilities, using the integer transition in
  [Duda, §2.3](https://arxiv.org/pdf/1311.2540#page=8). The decoder reads the
  vector first. All symbol masses are positive integers.
- [codec.py](codec.py) sorts the vertices by adjacency to a small fixed set,
  tries all 16 shifts, and uses a raw upper triangle if it is shorter.
- [check.py](check.py) checks integer weights, all labeled graphs on one to five
  vertices, and examples on 100 vertices. The small cases use an independent
  permutation expansion of the characteristic polynomials, an exhaustive clique
  test, and all 16 round trips for the selected direction.

With the fixed seed in the checker, a random 100-vertex graph at threshold 30
uses 4,735 bits. The same graph at threshold 54 gives the single bit `0`. A
planted clique of size 30 followed by a permutation gives a 4,545-bit example at
threshold 30. These finite lengths illustrate the branches. They do not measure
the asymptotic worst case.
