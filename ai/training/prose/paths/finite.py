"""Enumerate small finite collections and all their admissible choices."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations_with_replacement, product

type Sites = set[tuple[int, int]]
type Cost = tuple[int, int]


def rights(rows: tuple[str, ...]) -> dict[str, Sites]:
    """Index every nonempty adjacent Collection by its last position."""
    out: dict[str, Sites] = defaultdict(set)
    for i, row in enumerate(rows):
        for p in range(len(row)):
            for u in range(p + 1):
                out[row[u : p + 1]].add((i, p))
    return out


def compare_costs(
    q: str, r: str, support: set[str], widths: list[int], stride: int
) -> bool:
    """Try all legal amounts of release at all legal cuts."""
    if not widths[0]:
        return False
    schedules = {(widths[0], 0, 0)}
    events = 0
    held = widths[0]
    for start in range(0, len(r), stride):
        end = min(start + stride, len(r))
        block = r[start:end]
        prefix = q + r[:start]
        schedules = {
            (j + len(block), times + (j < old), total + old - j)
            for old, times, total in schedules
            for j in range(1, old + 1)
            if prefix[-j:] + block in support
        }
        if widths[end] <= len(block):
            if schedules:
                raise ValueError("Impossible block admitted")
            return False
        if widths[end] < held + len(block):
            held = 1
            events += 1
        held += len(block)
    loss = widths[0] + len(r) - widths[-1]
    costs: set[Cost] = {(times, total) for _, times, total in schedules}
    if (
        (events, loss) not in costs
        or min(costs)[0] != events
        or min(total for _, total in costs) != loss
    ):
        raise ValueError("A minimum disagrees with enumeration")
    return True


def check(
    rows: tuple[str, ...],
    sites: dict[str, Sites],
    support: set[str],
    q: str,
    r: str,
) -> tuple[int, int]:
    """Check site identities, threshold, terminal and release counts."""
    prefixes = [q + r[:i] for i in range(len(r) + 1)]
    widths = [
        max((j for j in range(1, len(s) + 1) if s[-j:] in support), default=0)
        for s in prefixes
    ]
    w = widths[0]
    h = len(r)
    end = widths[-1]
    if end > w + h:
        raise ValueError("Projection bound exceeded")
    for v in range(1, len(q) + 1):
        before = sites.get(q[-v:], set())
        advanced = {(i, p + h) for i, p in before if rows[i][p + 1 : p + 1 + h] == r}
        if advanced != sites.get(q[-v:] + r, set()):
            raise ValueError("Surviving sites disagree")
    attached = w and q[-w:] + r in support
    if w and attached != (end == w + h):
        raise ValueError("Joint support and width equality disagree")
    # Reopen after each step, requiring the joint threshold each time.
    reachable = all(
        v > 0 and prefix[-v:] + word in support
        for prefix, v, word in zip(prefixes[:-1], widths[:-1], r, strict=True)
    )
    if bool(attached) != reachable:
        raise ValueError("Reopening changed what is reachable")
    if reachable:
        origins = sites[q[-w:]]
        terminal = {(i, p + h) for i, p in origins if rows[i][p + 1 :] == r}
        final = {(i, p) for i, p in sites[(q + r)[-end:]] if len(rows[i]) == p + 1}
        if terminal != final:
            raise ValueError("End differs")
    return int(reachable), sum(
        compare_costs(q, r, support, widths, k) for k in (1, 2, 3)
    )


def enumerate_cases() -> tuple[int, int, int, int]:
    """All unordered triples of binary rows of lengths 1 to 3 with repetition."""
    words = ["".join(word) for n in range(1, 4) for word in product("ab", repeat=n)]
    count = total = reachable = flexible = 0
    for rows in combinations_with_replacement(words, 3):
        count += 1
        sites = rights(rows)
        # The fourth case groups the first two rows into one article.
        for pages, k in (
            ((0, 1, 2), 1),
            ((0, 1, 2), 2),
            ((0, 1, 2), 3),
            ((0, 0, 1), 2),
        ):
            support = {
                word
                for word, group in sites.items()
                if len({pages[i] for i, _ in group}) >= k
            }
            for q, r in product([*words, "?", "?a", "b?"], [*words, "?"]):
                kept, possible = check(rows, sites, support, q, r)
                total += 1
                reachable += kept
                flexible += possible
    return count, total, reachable, flexible


def vote(
    rows: list[str], prefix: str, *, whole: bool, short: bool = False, k: int = 1
) -> str:
    """Count from raw rows, using a dot for End and physical order for ties."""
    for width in range(len(prefix), 0, -1):
        tail = prefix[-width:]
        if sum(tail in row for row in rows) >= k:
            break
    else:
        return ""
    sites = [
        (row[:i], (row[i:] + ".")[:6]) for row in rows for i in range(1, len(row) + 1)
    ]
    replies = [answer for left, answer in sites if left.endswith(tail)]
    if whole:
        return Counter(replies).most_common(1)[0][0]
    out = ""
    for j in range(6):
        choices = Counter(answer[j] for answer in replies)
        if short and not j:

            def counts(mass: str) -> list[int]:
                return [
                    sum(
                        answer[0] == mass and left.endswith(prefix[-v:])
                        for left, answer in sites
                    )
                    for v in range(width, 0, -1)
                ]

            word = max(choices, key=counts)
        else:
            word = choices.most_common(1)[0][0]
        out += word
        if word == ".":
            break
        replies = [answer for answer in replies if answer[j] == word]
    return out


if __name__ == "__main__":
    print("rows, cases, attached, feasible over three strides")
    print(*enumerate_cases())
