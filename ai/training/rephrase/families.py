"""Transfer a change of spelling learned between complete interval exchanges."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.rephrase.exchanges import OUT, TRAIN, read, sentences
from ai.training.rephrase.optional import slots
from ai.training.rephrase.run import capitals, choice

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.rephrase.exchanges import Exchange, Words

type Scores = dict[str, tuple[int, float]]
type Families = dict[tuple[str, str], Scores]


class Transfer(NamedTuple):
    """The evidence for a change, omitting the exact stem to be rewritten."""

    a: str
    b: str
    stems: int
    count: int
    share: float


def prefix(x: str, y: str) -> str:
    """Keep precisely the letters before the first difference."""
    i = 0
    while i < min(len(x), len(y)) and x[i] == y[i]:
        i += 1
    return x[:i]


def families(pairs: Iterable[Exchange]) -> Families:
    """Record each differing right end under its common left end."""
    result: Families = defaultdict(dict)
    for p in pairs:
        x, y = " ".join(p.x), " ".join(p.y)
        if x[0] != y[0]:
            continue
        left = prefix(x, y)
        score = p.frames / (p.first + p.second - p.frames)
        result[(x[len(left) :], y[len(left) :])][left] = (p.frames, score)
    return result


def siblings(x: str, y: str, group: Scores) -> Transfer | None:
    """Require two other beginnings and equal influence for each."""
    left = prefix(x, y)
    a, b = x.split(), y.split()
    if a[0] == b[0] or a[-1] == b[-1]:
        return None
    others = [v for word, v in group.items() if word != left]
    if len(others) < 2:
        return None
    return Transfer(
        x,
        y,
        len(others),
        sum(c for c, _ in others),
        sum(r for _, r in others) / len(others),
    )


def transfer(forms: set[str], table: Families) -> Iterator[Transfer]:
    """Try the endings at every noninitial position of an observed Mass."""
    by_first: dict[str, list[tuple[str, Scores]]] = defaultdict(list)
    for (x, y), scores in table.items():
        if len(scores) >= 2:
            by_first[x].append((y, scores))
    for x in sorted(forms):
        for i in range(1, len(x) + 1):
            for ending, family in by_first.get(x[i:], ()):
                y = x[:i] + ending
                if y in forms and (info := siblings(x, y, family)):
                    yield info


def frequent(rows: Iterable[Words]) -> set[str]:
    """Count each interval separately without comparing the remaining words."""
    result: Counter[str] = Counter()
    for row in rows:
        for _, (_, part, _) in slots(row):
            result[" ".join(part)] += 1
    return {s for s, n in result.items() if n >= 3}


def actual(rows: set[Words], guesses: Iterable[Transfer]) -> Counter[tuple[str, str]]:
    """Audit *all* literal exchanges, including short and crowded frames."""
    changes: dict[Words, list[Words]] = defaultdict(list)
    for entry in guesses:
        changes[tuple(entry.a.split())].append(tuple(entry.b.split()))
    seen: Counter[tuple[str, str]] = Counter()
    for row in rows:
        for i, (_, part, _) in slots(row):
            for other in changes.get(part, ()):
                if row[:i] + other + row[i + len(part) :] in rows:
                    seen[(" ".join(part), " ".join(other))] += 1
    return seen


def generate() -> set[Words]:
    """Write all transferred forms with an independent audit of direct use."""
    families_by_end = families(read())
    forms = frequent(sentences())
    print(len(forms), "forms", flush=True)
    guesses = list(transfer(forms, families_by_end))
    print(len(guesses), "transfers", flush=True)
    direct = actual(set(sentences()), guesses)
    print(len(direct), "literal exchanges", flush=True)
    with (OUT / "family.tsv").open("w", encoding="utf-8") as f:
        for g in guesses:
            print(*g, direct[(g.a, g.b)], file=f, sep="\t")
    return {tuple(s.split()) for g in guesses for s in (g.a, g.b)}


def recipients() -> set[Words]:
    """Include the alternatives to the free placement rule for a separate check."""
    with TRAIN.open(encoding="utf-8") as stream:
        upper = capitals(stream)
    allowed: set[Words] = set()
    for pair in read():
        item = choice(pair, upper, 0)
        if not item.capital or item.retains:
            allowed.update((pair.x, pair.y))
    return allowed


def main() -> None:
    """Discover spelling families and separately index the licensed destinations."""
    needed = generate() | recipients()
    positions: dict[Words, set[tuple[str, str]]] = {w: set() for w in needed}
    for row in sentences():
        for _, (left, part, right) in slots(row):
            if part in positions:
                positions[part].add((left, right))
    print(len(needed), "targets", sum(map(len, positions.values())), "positions")
    with (OUT / "recipient.tsv").open("w", encoding="utf-8") as f:
        for part in sorted(positions):
            text = " ".join(part)
            for left, right in sorted(positions[part]):
                print(text, left, right, sep="\t", file=f)


if __name__ == "__main__":
    main()
