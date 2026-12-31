"""Keep the previously proposed exchanges, with no access to evaluation material."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.bridges.sets import ORDERS
from ai.training.lexicon.observations.derive import CORPORA, OUT
from ai.training.lexicon.observations.senses.screen import WORK

if TYPE_CHECKING:
    from collections.abc import Iterator

type Proposals = dict[str, dict[str, set[str]]]


def rows(filename: str) -> Iterator[list[str]]:
    """Read only the sealed position ledgers."""
    with (OUT / f"{filename}.tsv").open(encoding="utf-8") as f:
        for line in f:
            yield line.rstrip("\n").split("\t")


def word(token: str) -> bool:
    """Keep exact lower-case alphabetic Masses of at least two letters."""
    return len(token) >= 2 and token.isalpha() and token.casefold() == token


def nominations() -> Iterator[tuple[str, str, str]]:
    """Retain direction for the earlier open search, both ways elsewhere."""
    for mode, x, y, *_ in rows("ranked"):
        yield x, y, mode
    for name in CORPORA:
        for guard, x, y, step, *_ in rows(name):
            if int(step):
                origin = f"{name}-{guard}-{step}"
                yield x, y, origin
                yield y, x, origin
    for half in ("half0", "half1"):
        for x, y, *_ in rows(half):
            yield x, y, half
    for a, b, c, d, answers, _ in rows("quartets"):
        group = a, b, c, d
        if len(answers) == 1:
            for i, j in ORDERS[int(answers)]:
                yield group[i], group[j], "quartet"
                yield group[j], group[i], "quartet"


def proposals() -> Proposals:
    """Read each nominated pair once, retaining all origins."""
    choices: Proposals = {}
    with (WORK / "partners.tsv").open(encoding="utf-8") as f:
        for row in f:
            x, y, *tags = row.split()
            choices.setdefault(x, {})[y] = set(tags)
    return choices


def frames() -> dict[str, list[list[str]]]:
    """Keep the open choices and all five earlier replacements, even one-letter words."""
    groups: dict[str, list[list[str]]] = {}
    for method, x, y, _, *other in rows("ranked"):
        if method == "Frame":
            parts = groups.setdefault(x, [[] for _ in range(6)])
            for group, item in zip(parts, [y, *other], strict=True):
                group.append(item)
    return groups


def write() -> None:
    """Save the complete directional set before asking any question of a usage."""
    WORK.mkdir(parents=True, exist_ok=True)
    signals: defaultdict[tuple[str, str], set[str]] = defaultdict(set)
    for x, y, method in nominations():
        if word(x) and word(y) and x != y:
            signals[(x, y)].add(method)
    with (WORK / "partners.tsv").open("w", encoding="utf-8") as f:
        for (x, y), tags in sorted(signals.items()):
            print(x, y, *sorted(tags), sep="\t", file=f)
    heads = proposals()
    print("directed", len(signals), "heads", len(heads))
    print(
        "methods", sorted(Counter(t for tags in signals.values() for t in tags).items())
    )
    selected = frames()
    print("open", len(selected), sum(len(items[0]) for items in selected.values()))


if __name__ == "__main__":
    write()
