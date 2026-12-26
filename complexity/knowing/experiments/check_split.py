"""Small field projections, pairwise constraints and vertex counts for Split Symbols."""

from __future__ import annotations

from collections import Counter, deque
from itertools import combinations, product
from math import comb

from .check import equal, require

# X²+X+1, X³+X+1, X⁴+X+1
MODULI = {2: 0b111, 3: 0b1011, 4: 0b10011}
type Word = tuple[int, ...]
type Endpoint = tuple[int, int]  # role and parity mask on the label
type Port = tuple[int, int]  # field point and bit number


def mul(a: int, b: int, v: int) -> int:
    """Carry-free product followed by polynomial division."""
    u = 0
    for i in range(v):
        if (b >> i) & 1:
            u ^= a << i
    while u >= (1 << v):
        u ^= MODULI[v] << (u.bit_length() - v - 1)
    return u


def words(v: int, d: int) -> set[Word]:
    """Generate the reference language via the monomial basis, without halving."""
    q = 1 << v

    def horner(p: Word, x: int) -> int:
        y = 0
        for c in reversed(p):
            y = mul(x, y, v) ^ c
        return y

    return {tuple(horner(p, i) for i in range(q)) for p in product(range(q), repeat=d)}


class Parts:
    """A part is a domain. Incompatible pairs are missing edges."""

    def __init__(self, v: int, d: int):
        """Construct role domains and allowed pairs for the whole field."""
        self.v = v
        self.domains: list[set[int]] = []
        self.adj: list[dict[int, set[tuple[int, int]]]] = []
        self.left = [self.add(1 << (v // 2)) for _ in range(1 << v)]
        self.right = [self.add(1 << (v - v // 2)) for _ in range(1 << v)]
        ports = {}
        for x in range(1 << v):
            for j in range(v):
                if j < v // 2:
                    ports[(x, j)] = (self.left[x], 1 << j)
                else:
                    ports[(x, j)] = (self.right[x], 1 << (j - v // 2))
        self.check_word(tuple(range(1 << v)), d, ports)
        q = 1 << v
        equal(len(self.domains), 2 * q + q * (1 + v * v + v**3))
        require(
            sum(map(len, self.domains))
            <= 2 * q * (1 << ((v + 1) // 2)) + 4 * q * (1 + v * v + v**3)
        )

    def add(self, size: int = 4) -> int:
        """Allocate a part and return its index."""
        i = len(self.domains)
        self.domains.append(set(range(size)))
        self.adj.append({})
        return i

    def compare(self, a: Endpoint, b: Endpoint) -> None:
        """Require equal parities on the two specified subsets of label bits."""
        i, x = a
        j, y = b
        require(i != j)
        allowed = {
            (p, q)
            for p in self.domains[i]
            for q in self.domains[j]
            if ((p & x).bit_count() ^ (q & y).bit_count()) % 2 == 0
        }
        if j in self.adj[i]:
            allowed &= self.adj[i][j]
        self.adj[i][j] = allowed
        self.adj[j][i] = {(q, p) for p, q in allowed}

    def check_word(self, s: Word, d: int, out: dict[Port, Endpoint]) -> None:
        """Add all constraints for a single word on this additive domain."""
        if len(s) == 1:
            leaf = self.add()
            if d == 0:
                for bit in out.values():
                    self.compare((leaf, 0), bit)
            return
        a = s[-1]
        g = {x: mul(x, x ^ a, self.v) for x in s}
        t = tuple(sorted(set(g.values())))
        equal(2 * len(t), len(s))
        u = {(x, i): (self.add(), 1) for x in t for i in range(self.v)}
        w = {(x, i): (self.add(), 1) for x in t for i in range(self.v)}
        self.check_word(t, (d + 1) // 2, u)
        self.check_word(t, d // 2, w)
        for x in s:
            for j in range(self.v):
                before = u[(g[x], j)]
                for i in range(self.v):
                    gate = self.add()
                    self.compare((gate, 1), before)
                    self.compare((gate, 2), w[(g[x], i)])
                    before = (gate, 3 if (mul(x, 1 << i, self.v) >> j) & 1 else 1)
                self.compare(before, out[(x, j)])

    def solves(self, y: Word) -> bool:
        """Search for a full clique with the split vertices already fixed."""
        domains = list(self.domains)
        for x, z in enumerate(y):
            domains[self.left[x]] = {z % (1 << (self.v // 2))}
            domains[self.right[x]] = {z >> (self.v // 2)}
        return self.search(domains, list(range(len(domains))))

    def search(self, domains: list[set[int]], start: list[int]) -> bool:
        """Propagate missing edges and branch on inequivalent choices."""
        todo = deque(start)
        while todo:
            i = todo.popleft()
            for j, rel in self.adj[i].items():
                keep = {b for a, b in rel if a in domains[i] and b in domains[j]}
                if not keep:
                    return False
                if domains[j] != keep:
                    domains[j] = keep
                    todo.append(j)

        # Labels with the same edges to every remaining choice are twins.
        best: list[int] | None = None
        branch = -1
        for i, ds in enumerate(domains):
            if len(ds) <= 1:
                continue
            keys = {
                tuple(
                    (j, b)
                    for j, r in self.adj[i].items()
                    for b in domains[j]
                    if (x, b) in r
                ): x
                for x in ds
            }
            if len(keys) > 1 and (best is None or len(keys) < len(best)):
                best = list(keys.values())
                branch = i
        if best is None:
            return True
        for x in best:
            attempt = domains.copy()
            attempt[branch] = {x}
            if self.search(attempt, [branch]):
                return True
        return False


def closures(family: set[Word]) -> bytearray:
    """All 4 by 4 tables containing some support of the given family."""
    yes = bytearray(1 << 16)
    for y in family:
        yes[sum(1 << (4 * i + a) for i, a in enumerate(y))] = 1
    for b in range(16):
        for x in range(1 << 16):
            if x & (1 << b):
                yes[x] |= yes[x ^ (1 << b)]
    return yes


def tiny() -> None:
    """Compare cliques to direct evaluations on all binary four-by-four tables."""
    for d in range(6):
        graph = Parts(2, d)
        accepted = {y for y in product(range(4), repeat=4) if graph.solves(y)}
        reference = words(2, d)
        equal(accepted, reference, d)
        yes = closures(accepted)
        # Directly test presence of the appropriate vertex pairs on each table.
        labels = [sum(1 << (4 * i + z) for i, z in enumerate(y)) for y in reference]
        for table, actual in enumerate(yes):
            equal(bool(actual), any(table & m == m for m in labels), d, table)
        print(
            f"F4 d={d}, roles={len(graph.domains)}, words={len(accepted)}, accepted tables={sum(yes)}/65536"
        )


def counts(v: int, ell: int) -> None:
    """Check both cases in the multiplicity bound for every realizable R."""
    q = 1 << v
    polys = words(v, 2 * ell)
    equal(len(polys), q ** (2 * ell))
    for r in range(ell, q + 1):
        for rows in combinations(range(q), r):
            ways = Counter(tuple(y[i] for i in rows) for y in polys)
            equal(set(ways.values()), {q ** max(0, 2 * ell - r)})
            require(comb(r, ell) * max(ways.values()) <= q**ell)
    print(
        f"F{q} ell={ell}, {len(polys)} polynomials, {sum(comb(q, r) for r in range(ell, q + 1))} row sets"
    )


def split(v: int, d: int) -> None:
    """Check all coefficient vectors at a larger alphabet by forward combination."""
    q = 1 << v

    def generate(s: Word, bound: int) -> set[Word]:
        if len(s) == 1:
            return {(z,) for z in range(q if bound else 1)}
        a = s[1]
        image = tuple(mul(x, x ^ a, v) for x in s)
        t = tuple(sorted(set(image)))
        equal(2 * len(t), len(s))
        rows = [t.index(z) for z in image]
        left = generate(t, (bound + 1) // 2)
        right = generate(t, bound // 2)
        return {
            tuple(u[r] ^ mul(x, w[r], v) for r, x in zip(rows, s, strict=True))
            for u, w in product(left, right)
        }

    merged = generate(tuple(range(q)), d)
    equal(merged, words(v, d), v, d)
    print(f"F{q} d={d}, {len(merged)} distinct evaluation words")


def main() -> None:
    """Run every finite check."""
    tiny()
    for v in (2, 3):
        for ell in (1, 2):
            counts(v, ell)
    for v, limit in ((3, 4), (4, 3)):
        for d in range(limit + 1):
            split(v, d)


if __name__ == "__main__":
    main()
