"""Use word pairs inferred in training to test changes at the end of a spelling."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.editions.discover.bridges import read, save
from ai.training.editions.discover.common import PRIMARY, pair

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.editions.discover.common import Pair

type Terms = set[tuple[str, str]]


def matching(left: set[str], right: set[str]) -> Iterator[tuple[str, str]]:
    """Consider all distinct spellings with the first three letters in common."""
    table: dict[str, set[str]] = defaultdict(set)
    for y in right:
        if len(y) >= 3:
            table[y[:3]].add(y)
    for x in left:
        if len(x) >= 3:
            for y in table[x[:3]]:
                if x != y:
                    yield x, y


def change(x: str, y: str) -> Pair:
    """Keep the entire common beginning and record both remaining Collections."""
    k = 0
    while k < min(len(x), len(y)) and x[k] == y[k]:
        k += 1
    return x[k:], y[k:]


def changes(edges: Iterable[Pair]) -> Counter[Pair]:
    """Count once per shared beginning within each ending change."""
    return Counter(
        change(x, y) for x, y in edges if x != y and len(x) >= 3 and x[:3] == y[:3]
    )


def dictionary(path: Path) -> set[str]:
    """Count neither repetitions nor position in the file."""
    return set(path.read_text(encoding="utf-8").split())


def generate(src: Path, dest: Path, left: set[str], right: set[str]) -> None:
    """Propose words using ending exchanges found on at least three stems."""
    known_a, known_b = (dictionary(src / f"{e}.txt") for e in pair(PRIMARY))
    known = known_a | known_b
    base = read(src / "gap_either.words")
    inferred = changes(base)
    controls = changes(matching(known_a, known_b))
    learned = {k for k, f in inferred.items() if f >= 3}
    blind = set(sorted(controls, key=lambda k: (-controls[k], k))[: len(learned)])
    with (dest / "changes.tsv").open("w", encoding="utf-8") as f:
        for a, b in sorted(learned | blind):
            print(
                a,
                b,
                inferred[(a, b)],
                controls[(a, b)],
                int((a, b) in learned),
                int((a, b) in blind),
                sep="\t",
                file=f,
            )
    possible = set(matching(left, right))
    novel = {(x, y) for x, y in possible if x not in known or y not in known}
    for label, keys in (("ends", learned), ("raw", blind)):
        offers = {xy for xy in possible if change(*xy) in keys}
        save(dest / (label + "_mass.words"), offers)
        save(dest / (label + "_new_mass.words"), base | (offers & novel))
        save(dest / (label + "_more_mass.words"), base | offers)
