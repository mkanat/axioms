# When should a record change a reading?

> **[Proposed Rules](../README.md)** · The delay, the repeated step and the
> equal-share motion are three extra instructions. The record itself can be
> checked independently.

[The hand](../what_exists_now.md) · [The last two readings](../the_last_two.md)
· [Checks of the record itself](../../axioms/checks/current.md)

Use the two Python blocks in [the record checks](../../axioms/checks/current.md)
as the first part of this calculation. They define the midpoint, the switch and
the positions. In `physics/gravity/notes` run

````sh
awk '/^```python$/ {p=1; next} /^```$/ {p=0} p' axioms/checks/current.md rules/checks/recorded_motion.md | python3 -
````

## Switch settings

At a distance of $201/100$ gaps the proposed pulse is already one mark later
than it is at two gaps.

```python
from math import ceil


def read(h, n, r):
    bits = settings(h, n)
    for j in range(n - 1, 0, -1):
        if r / 2 <= Q(n - j, 2):
            return bits[j - 1]
    return 0


pulse = (1, 0, 0, 0, 0, 0)
assert hand(pulse) == Q(3, 128)
for r in (2, 5, Q(201, 100)):
    seen = [n for n in range(1, 7) if read(hand(pulse[:n]), n, r)]
    assert seen == [1 + ceil(r)]
    print(r, seen)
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
