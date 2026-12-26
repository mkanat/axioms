"""Finite checks of Logarithmic Queries to Sparse Sets."""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable
from itertools import combinations, product

from .check import equal, require

type Pool = set[int]
type Query = Callable[[int, int], int]
type Test = Callable[[int], int]


def separated(pools: list[Pool], ask: Test) -> bool:
    """Only a range with at least two addresses can make a group lose."""
    seen: set[int] = set()
    for pool in pools:
        values = {ask(x) for x in pool}
        if len(values) > 1:
            if seen & values:
                return False
            seen.update(values)
    return True


def select(pool: Pool, ask: Test, need: int) -> list[int]:
    """Fewest addresses supplying at least need rows from this pool."""
    chosen: list[int] = []
    for value, freq in Counter(map(ask, pool)).most_common():
        chosen.append(value)
        need -= freq
        if need <= 0:
            return chosen
    raise AssertionError("too few rows")


def separate(pools: list[Pool], ask: Test) -> list[Pool]:
    """Assign a constant value or remove a small range from all later pools."""
    keep = max(1, min(map(len, pools)) // (2 * len(pools)))
    todo = dict(enumerate(pools))
    saved = [set[int]() for _ in pools]
    while todo:
        choices = {j: select(pool, ask, keep) for j, pool in todo.items()}
        best = min(todo, key=lambda j: len(choices[j]))
        values = set(choices[best])
        saved[best] = {x for x in todo.pop(best) if ask(x) in values}
        if len(values) > 1:
            for j, current in todo.items():
                loss = {x for x in current if ask(x) in values}
                require(len(loss) < 2 * keep)
                todo[j] = current - loss
    require(separated(saved, ask))
    for new, old in zip(saved, pools, strict=True):
        require(new <= old and len(new) >= keep)
    return saved


def check_separation() -> None:
    """Overlapping pools and both singleton and diffuse address ranges."""
    n, target = 9, 2
    shape = [set(range(a, a + 8)) for a in (0, 1)]
    count = 0
    for sizes in product(range(1, 5), repeat=4):
        if sum(sizes) != n:
            continue
        data = [i for i, n in enumerate(sizes) for _ in range(n)]
        for permutation in range(1, n):
            if permutation % 3 == 0:
                continue
            row = [data[(i * permutation) % n] for i in range(n)]
            separate(shape, row.__getitem__)
            count += 1
    diffuse = separate(shape, int)
    require(all(len(s) == target for s in diffuse))
    require(diffuse[0].isdisjoint(diffuse[1]))
    require(separated([{0}, {0, 1}], int))
    require(not separated([{0, 1}, {1, 2}], int))
    print(f"{count} pairs of overlapping pools, plus diffuse and constant ranges")


def words(width: int) -> range:
    """Keep the length of the binary history with a leading one."""
    return range(1 << width, 2 << width)


def extend(history: int, word: int) -> int:
    """Append the reply word, dropping its leading one."""
    return (history << (word.bit_length() - 1)) | (
        word ^ (1 << (word.bit_length() - 1))
    )


def blocks(
    pool: Pool, ask: Query, shape: tuple[int, int], depth: int, h: int = 1
) -> list[tuple[int, Pool]]:
    """Return the final answer history and available seeds at each leaf."""
    size, width = shape
    if not depth:
        return [(h, pool)]
    pools = [pool] * size
    for slot in range(1, 1 << width):
        pools = separate(pools, lambda x, s=slot: ask(x, extend(h, s)))
    return [
        leaf
        for p in pools
        for word in words(width)
        for leaf in blocks(p, ask, shape, depth - 1, extend(h, word))
    ]


def verify(
    rows: list[int],
    program: tuple[Query, Query],
    test: Test,
    params: tuple[int, int, int],
    h: int = 1,
) -> bool:
    """Verify with just one seed per leaf, without a marked set."""
    size, width, depth = params
    ask, post = program
    if len(rows) != (size << width) ** depth:
        return False
    if not depth:
        return post(rows[0], h) != test(rows[0])
    step = len(rows) // size
    group = [set(rows[a : a + step]) for a in range(0, len(rows), step)]
    if not all(
        separated(group, lambda x, i=s: ask(x, extend(h, i)))
        for s in range(1, 1 << width)
    ):
        return False
    sub = step >> width
    return all(
        verify(
            rows[a : a + sub], program, test, (size, width, depth - 1), extend(h, word)
        )
        for j in range(size)
        for i, word in enumerate(words(width))
        for a in [j * step + i * sub]
    )


def run(ask: Query, post: Query, x: int, steps: int, active: set[int]) -> int:
    """Simulate one actual adaptive transcript, with repeated probes allowed."""
    h = 1
    for _ in range(steps):
        h = 2 * h + int(ask(x, h) in active)
    return post(x, h)


def columns() -> list[int]:
    """Generate a four-wise independent subset of the rows for an identity map."""
    total = 32
    forms: list[int] = []
    pairs: set[int] = set()
    for a in range(1, 4096, 2):
        new = {a ^ b for b in forms}
        if new.isdisjoint(pairs):
            forms.append(a)
            pairs.update(new)
        if len(forms) == total:
            break
    # Four different forms cannot sum to zero, and every odd sum is odd.
    equal(len(forms), total)
    equal(len(pairs), 496)
    require(0 not in pairs)
    require(all(a ^ b ^ c ^ d for a, b, c, d in combinations(forms, 4)))
    return forms


def check_program(ask: Query, post: Query, width: int, depth: int, marks: int) -> None:
    """Search for short certificates, then simulate each real sparse oracle."""
    forms = columns()
    size = marks * ((1 << width) - 1) + 1
    rows = set(range(4096))
    leaves = blocks(rows, ask, (size, width), depth)
    equal(len(leaves), (size << width) ** depth)
    addresses = {ask(x, h) for x in rows for h in range(1, 1 << (width * depth))}
    tables = [
        set(s) for k in range(marks + 1) for s in combinations(sorted(addresses), k)
    ]
    count = 0
    for a in forms:

        def test(x: int, col: int = a) -> int:
            return (x & col).bit_count() % 2

        cert = [next((x for x in p if post(x, h) != test(x)), -1) for h, p in leaves]
        if -1 in cert:
            continue
        require(verify(cert, (ask, post), test, (size, width, depth)))
        require(not verify(cert[:-1], (ask, post), test, (size, width, depth)))
        for active in tables:
            require(
                any(run(ask, post, x, width * depth, active) != test(x) for x in cert)
            )
        count += 1
    # The one-query example satisfies both size inequalities with t=4.
    if (width, depth, marks) == (1, 1, 1):
        require(min(len(p) for _, p in leaves) > len(rows) // 8)
        require(count >= len(forms) - 4 * len(leaves))
    require(count > 0)
    print(
        f"{depth} x {width} questions, {len(leaves)} leaves, {count} excluded columns, {len(tables)} tables"
    )


def controls() -> None:
    """Fool two tempting weaker checks with a table of size one."""

    def ask(x: int, _h: int) -> int:
        return x

    def post(_x: int, h: int) -> int:
        return h % 2

    # The marked set {1} answers both rows correctly. One group has
    # no clashes with other groups, but the numerical premise fails.
    fake = [1, 0]
    require(verify(fake, (ask, post), int, (1, 1, 1)))
    require(all(run(ask, post, x, 1, {1}) == x for x in fake))
    # Supply two groups. Each leaf still disagrees. Their varying
    # ranges now intersect, so the complete verifier must reject.
    require(not verify(fake * 2, (ask, post), int, (2, 1, 1)))
    require(not verify([0] * 4, (ask, post), int, (2, 1, 1)))


def main() -> None:
    """Compare the tree verifier with direct table simulation."""
    check_separation()
    check_program(lambda x, h: (x * 7 + h) % 23, lambda x, h: x % 2 ^ (h % 2), 1, 1, 1)
    check_program(
        lambda x, h: (x + 3 * h) % 13, lambda x, h: (x ^ h).bit_count() % 2, 1, 2, 2
    )
    check_program(
        lambda x, h: ((x & 7) * h + h // 2) % 11, lambda x, h: (x + h) % 2, 2, 2, 1
    )
    controls()
    print("Budget, overlap and leaf controls passed")


if __name__ == "__main__":
    main()
