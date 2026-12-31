"""Compare full rotations with two cheaper sources of possible openings."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.movement_letters.cuts import Columns, divide
from ai.training.movement_letters.motions import (
    MAX_HEAD,
    MAX_OPENING,
    MIN_TAIL,
    WORK,
    Inventory,
    sources,
    unique,
)
from ai.training.movement_letters.revise import Revise
from ai.training.questions.run import Observations

if TYPE_CHECKING:
    from collections.abc import Collection


def frequencies(
    statements: Collection[str], questions: Collection[str]
) -> Counter[tuple[str, str]]:
    """Count the weaker opening without checking the rest of the two rows."""
    counts: Counter[tuple[str, str]] = Counter()
    for size in range(2, MAX_HEAD + MAX_OPENING + 1):
        need = size + MIN_TAIL
        old = Counter(s[:size] for s in statements if len(s) >= need)
        new = Counter(q[:size] for q in questions if len(q) >= need)
        for text, n in new.items():
            for i in range(max(1, size - MAX_OPENING), min(size, MAX_HEAD + 1)):
                h, a = text[:i], text[i:]
                if a + h != text and (m := old[(a + h)]):
                    counts[(a, h)] = min(n, m)
    return counts


def best(counts: Counter[str], n: int) -> frozenset[str]:
    """Keep the largest n counts with alphabetical priority at the cutoff."""
    return frozenset(sorted(counts, key=lambda x: (-counts[x], x))[:n])


def leading(support: Counter[tuple[str, str]], roles: Inventory) -> Inventory:
    """Require two heads, then match the sizes of both original inventories."""
    previous: Counter[str] = Counter()
    evidence: dict[str, set[str]] = defaultdict(set)
    for (a, h), n in support.items():
        previous[a] += n
        evidence[a].add(h)
    candidates = Counter({a: n for a, n in previous.items() if len(evidence[a]) > 1})
    openings = best(candidates, len(roles.openings))
    heads: Counter[str] = Counter()
    for (a, h), n in support.items():
        if a in openings:
            heads[h] += n
    return Inventory(openings, best(heads, len(roles.heads)))


def alternatives() -> dict[str, Inventory]:
    """Omit matching the tail, or allow movements only at inferred cuts."""
    assigned = Inventory.shared(Counter((r.opening, r.head) for r in unique()))
    broad = frequencies(*sources())
    print("Reversed prefixes", len(broad))
    reduced = leading(broad, assigned)
    initial = Observations("inferred", folder=WORK / "inferred")
    ready = Inventory(
        frozenset("".join(g) for g in initial.openings),
        frozenset(initial.mobile),
    )
    return {"no_tail": reduced, "prior": ready}


def prepare() -> None:
    """Use the identical second pass and internal cuts for both controls."""
    groups = alternatives()
    book = Columns.observe()
    for name, roles in groups.items():
        print(name, "openings", sorted(roles.openings))
        print(name, "heads", sorted(roles.heads))
        edits = divide(book, roles)
        with (WORK / f"{name}.cuts").open("w", encoding="ascii") as out:
            for word, i in sorted(edits.items()):
                print(word, i, file=out)
        review = Revise.choose(roles, book.occurrences, book.after(roles.openings))
        review.save(name)


if __name__ == "__main__":
    prepare()
