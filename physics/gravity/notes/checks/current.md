# Reading from what exists now

[One hand](../present/what_exists_now.md) ·
[Dated records](../present/finding_the_body.md) ·
[The last two readings](../present/the_last_two.md)

[Current.lean](Current.lean) checks the interval questions and exact recovery of
every finite list of switch settings. It checks the date and body test, the last
usable date for a stationary source, and reversal of any number of steps for a
function of the middle arrangement. It also checks the three distinct remainders
and the squared length comparison in one coordinate. Body indices in the height
proof start at zero, so the first index has height $1/2$ in the list of $C_i$.

From `space/lean/ReasonSpace` run

```sh
lake env lean ../../../physics/gravity/notes/checks/Current.lean
```

Run the following blocks together with Python 3.10 or newer. They use exact
fractions and drawings to check the constructions. They do not prove the whole
procedure implements every axiom. In particular the test for equal sums uses
coordinate equality, which
[Section 9.2](../../../gravity_from_similarity.md#92-how-to-compare-two-sums-of-steps)
implements with Collections.

## Switch settings

Check all 8,191 sequences of lengths zero through twelve. At a distance of
$201/100$ gaps the pulse is already one mark later than it is at two gaps.

```python
from fractions import Fraction as Q
from itertools import product
from math import ceil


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


def read(h, n, r):
    bits = settings(h, n)
    for j in range(n - 1, 0, -1):
        if r / 2 <= Q(n - j, 2):
            return bits[j - 1]
    return 0


hands = set()
for n in range(13):
    for bits in product([0, 1], repeat=n):
        h = hand(bits)
        assert settings(h, n) == bits
        assert h not in hands
        hands.add(h)
pulse = (1, 0, 0, 0, 0, 0)
assert hand(pulse) == Q(3, 128)
for r in (2, 5, Q(201, 100)):
    seen = [n for n in range(1, 7) if read(hand(pulse[:n]), n, r)]
    assert seen == [1 + ceil(r)]
    print(r, seen)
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

The left list replaces $j$ copies of $Y$ in the middle list by $B$ and $j-1$
copies of $X$. The right list replaces $j$ copies of $P$ by $T$. At a repeat
speed of $3/5$ the test first succeeds at $j=5$.

```python
def coast(j):
    B = point(6, 0)
    Y, X = point(Q(18, 5), 0), point(Q(21, 5), 0)
    P, T = axis(8), axis(9)
    K = [Y] * j + [P] * j
    A = [B] + [X] * (j - 1) + [P] * j
    C = [Y] * j + [T] * j
    padding = [D, E, T]
    while (2 * j + len(padding)).bit_count() != 1:
        padding.append(D)

    def mean(row):
        row = row + padding
        while len(row) > 1:
            row = [mid(a, b) for a, b in zip(row[::2], row[1::2])]
        return row[0]

    return dist2(mean(K), mean(A)) <= dist2(mean(K), mean(C))


assert [j for j in range(1, 8) if coast(j)] == [5, 6, 7]
```

## Reusing three Entities per body

The moving state is again a set with the newest mark supplied. Only the
independent check keeps an audit of the positions at all 25 dates. Compare every
earlier position on every completed step with that audit. Repeat with the
initial list order reversed. Nine Entities carry the readings in either run.
Their first calculated horizontal positions in the first run are $-2105/533$,
$451/442$ and $5477/1394$ in ruler gaps.

```python
def pull(x):
    # Test the previously proposed equal-shares motion in one dimension.
    out = []
    for p in x:
        f = Q(0)
        for q in x:
            if q == p:
                continue
            m = 2
            while (q - p) ** 2 > m * m:
                m += 1
            f += (q - p) / (m * (1 + m * m))
        out.append(f)
    return out


def advance(y, x):
    return tuple(2 * a - b + f for a, b, f in zip(x, y, pull(x)))


def read_three(cloud, T):
    D, E, marks, rest = clock(cloud, T)
    size = len(rest)
    assert size % 3 == 0
    addresses = {k: A for k, A in enumerate(keys(D, E, marks[0], size))}
    found = identify(D, E, rest, addresses)

    def row(t):
        return tuple(
            mid(A, found[k])[0] for k, A in addresses.items() if k % 3 == t % 3
        )

    return len(marks) - 1, addresses, found, row


def move(cloud, T):
    n, addresses, found, row = read_three(cloud, T)
    z = advance(row(n - 2), row(n - 1))
    for i, (now, want) in enumerate(zip(row(n), z)):
        if now != want:
            k = 3 * i + n % 3
            return found[k], reflect(point(want, 0), addresses[k])


def past(cloud, T):
    n, _, _, row = read_three(cloud, T)
    x, y = row(n), row(n - 1)
    yield x
    yield y
    for _ in range(n - 1):
        x, y = y, advance(x, y)
        yield y


def start(x, y):
    cloud = {D, E, axis(2), axis(3)}
    for k, A in enumerate(keys(D, E, axis(2), 3 * len(x))):
        p = (x, y, x)[k % 3][k // 3]
        cloud.add(reflect(point(p, 0), A))
    return cloud


def trial(a, b, steps):
    cloud = start(a, b)
    audit = [a, b]  # Only the test has access to the audit.
    for n in range(2, steps + 1):
        T = axis(n + 2)
        cloud.add(T)
        count = 0
        while change := move(cloud, T):
            perform(cloud, change)
            count += 1
            assert count <= len(a)
        assert len(cloud) == n + 3 + 3 * len(a)
        audit.append(advance(*audit[-2:]))
        assert list(past(cloud, T)) == audit[::-1]
    return audit


a = tuple(map(Q, (-4, 1, 6)))
b = tuple(map(Q, (-4, 1, 5)))
audit = trial(a, b, 24)
reverse = trial(a[::-1], b[::-1], 24)
assert audit == [x[::-1] for x in reverse]
print("dates", len(audit), "reused", len(a) * 3)
print("first move", audit[2])
```
