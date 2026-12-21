# Reading from what exists now

> **[Axiomatic derivations](../README.md)** · One construction recovers the
> settings of a switch. Another distinguishes two bodies after they exchange
> places.

[One hand](../constructions.md#one-hand-can-do-it) ·
[Dated records](../finding_the_body.md) ·
[Physical examples](../../rules/checks/recorded_motion.md)

[Current.lean](../../checks/Current.lean) checks the interval questions and
exact recovery of every finite list of switch settings. It checks the date and
body test, the last usable date for a stationary source, and reversal of any
number of steps for a function of the middle arrangement. It also checks the
three distinct remainders and the squared length comparison in one coordinate.
Body indices in the height proof start at zero, so the first index has height
$1/2$ in the list of $C_i$.

From `space/lean/ReasonSpace` run

```sh
lake env lean ../../../physics/gravity/notes/checks/Current.lean
```

Run the following blocks together with Python 3.10 or newer. They use exact
fractions and drawings to check the constructions. They do not prove the whole
procedure implements every axiom. In particular the test for equal sums uses
coordinate equality, which
[Section 9.2](../../../../gravity_from_similarity.md#92-how-to-compare-two-sums-of-steps)
implements with Collections.

## Switch settings

Check all 8,191 sequences of lengths zero through twelve. The hand starts at the
midpoint. Each choice places it in the selected half.

```python
from fractions import Fraction as Q
from itertools import product


def hand(bits):
    h = Q(1, 2)
    for b in bits:
        h = (h + b) / 2
    return h


def settings(h, n):
    lo, hi = Q(0), Q(1)
    out = []
    for j in range(n + 1):
        mid = (lo + hi) / 2
        if h == mid:
            return tuple(reversed(out))
        if h < mid:
            out.append(0)
            hi = mid
        else:
            out.append(1)
            lo = mid
    raise ValueError("not prepared")


hands = set()
for n in range(13):
    for bits in product([0, 1], repeat=n):
        h = hand(bits)
        assert settings(h, n) == bits
        assert h not in hands
        hands.add(h)
print("hands", len(hands))
```

## A pair changing places

The only arguments to `action` are an unordered set of positions and the newest
mark. The caller changes one position or adds one record. The next call has to
rediscover the clock and the outstanding work. After six exchanges the 25 points
include 14 dated records.

```python
# Horizontal coordinate, clock coordinate. No role attached to a point.
def point(x, h):
    return Q(x), Q(h)


def mid(a, b):
    return tuple((u + v) / 2 for u, v in zip(a, b))


def reflect(x, a):
    return tuple(2 * u - v for u, v in zip(x, a))


def dist2(x, y):
    return sum((u - v) ** 2 for u, v in zip(x, y))


def tie(x, a, b):
    return dist2(x, a) == dist2(x, b)


def axis(h):
    return point(0, h)


def clock(cloud, T):
    others = cloud - {T}
    P = min(others, key=lambda y: dist2(y, T))
    assert sum(tie(T, P, y) for y in others) == 1
    row = {0: T}
    for j in range(1, len(cloud) + 1):
        for Y in others:
            if all(y + j * t == t + j * p for y, t, p in zip(Y, T, P)):
                row[j] = Y
    last = max(row)
    D, E = row[last], row[last - 2]
    marks = [row[j] for j in reversed(range(last - 2))]
    return D, E, marks, others - {D, E, *marks}


def keys(D, E, U, count):
    c = E
    for i in range(count):
        c = mid(mid(D, E), c)
        yield mid(U, c)


def identify(D, E, rest, addresses):
    found = {}
    for R in rest:
        match = [key for key, A in addresses.items() if tie(mid(A, R), D, E)]
        (key,) = match
        assert key not in found
        found[key] = R
    return found


def action(cloud, T):
    D, E, marks, others = clock(cloud, T)
    bodies = {y for y in others if tie(y, D, E)}
    temp = {y for y in others if tie(y, mid(D, E), E)}
    ids = range(len(bodies) + len(temp))
    addresses = {
        (t, i): A
        for t, U in enumerate(marks)
        for i, A in enumerate(keys(D, E, U, len(ids)))
    }
    found = identify(D, E, others - bodies - temp, addresses)
    old = {key: mid(addresses[key], R) for key, R in found.items()}
    n = len(marks) - 1
    for i in ids:
        if (n, i) in found:
            continue
        X = old[n - 1, i]
        H = mid(E, X)
        if X in bodies:
            return X, H
        assert H in temp
        Z = old[n - 1, 1 - i]  # Swap the pair.
        return None, reflect(Z, addresses[n, i])
    for i in ids:
        H = mid(E, old[n - 1, i])
        if H in temp:
            return H, old[n, i]
    return old


def perform(cloud, change):
    remove, add = change
    assert add not in cloud
    if remove is not None:
        cloud.remove(remove)
    cloud.add(add)


D, E, T = axis(-1), axis(1), axis(2)
x = [point(-2, 0), point(2, 0)]
cloud = {D, E, T, *x}
for X, A in zip(x, keys(D, E, T, 2)):
    cloud.add(reflect(X, A))
for n in range(1, 7):
    T = axis(n + 2)
    cloud.add(T)
    for step in range(6):
        perform(cloud, action(cloud, T))
    old = action(cloud, T)
    assert set(x) <= cloud
    assert old == {(t, i): x[(t + i) % 2] for t in range(n + 1) for i in range(2)}
print("dated", len(old), "total", len(cloud))
```

## Choosing an old step using two present readings

[The arrival example](../../rules/checks/recorded_motion.md#choosing-an-old-step-using-two-present-readings)
assumes repeated motion and a delay.

## Reusing three Entities per body

[The reversible example](../../rules/checks/recorded_motion.md#reusing-three-entities-per-body)
assumes the equal-share Rule.
