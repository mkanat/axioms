"""Replay late discoveries and remove each newly available predecessor in turn."""

from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.revisions.spell.hidden import cases, expand, partition, seed
from ai.training.revisions.spell.initials import Alphabet, relations
from ai.training.revisions.spell.prepare import BASE
from ai.training.revisions.spell.scale import FRACTIONS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.spell.hidden import Example
    from ai.training.revisions.spell.initials import Relation


def sample(page: int, d: int) -> bool:
    """Reproduce the domain and inclusion condition of the nested training samples."""
    value = int.from_bytes(sha256(f"spell/{page}".encode()).digest()[:4], "big")
    return value * d < 2**32


def pages(examples: list[Example], a: str, b: str, known: Relation) -> int:
    """Count pages with exactly this link still unexplained."""
    offered = set()
    for e in examples:
        missing = [(u, v) for u, v, _ in e.positions if known.get(u) != v]
        if missing == [(a, b)]:
            offered.add(e.page)
    return len(offered)


def essential(
    examples: list[Example], a: str, b: str, known: Relation, latest: Relation
) -> str:
    """Erase both directions of one predecessor and test the same admission again."""
    keys = []
    if expand(examples, known).get(a) != b:
        raise ValueError("Unavailable late discovery")
    for u, v in sorted(latest.items()):
        if u > v:
            continue
        smaller = {x: y for x, y in known.items() if x not in {u, v}}
        if expand(examples, smaller).get(a) != b:
            keys.append(u + v)
    return ",".join(keys)


def bridges(folder: Path, examples: list[Example]) -> Iterator[tuple[str | int, ...]]:
    """Inspect each later admission under the actual mask used for its source."""
    additions: dict[int, dict[int, Relation]] = defaultdict(dict)
    with (folder / "rounds.tsv").open(encoding="utf-8") as f:
        for row in f:
            h, t, a, b, _ = row.rstrip("\n").split("\t")
            additions[int(h)].setdefault(int(t), {})[a] = b
    matrix = relations(folder)["start"]
    all_letters = set(matrix)
    for every in matrix.values():
        all_letters.update(every)
    for h, turns in sorted(additions.items()):
        remove = {x for x in all_letters if partition(x) == h}
        known = seed(matrix, remove)
        for t, new in sorted(turns.items()):
            if t == 1:
                known.update(new)
                continue
            latest = turns[t - 1]
            earlier = {a: b for a, b in known.items() if a not in latest}
            for a, b in sorted(new.items()):
                if partition(a) != h and h != -1:
                    continue
                # Only outgoing evidence from either endpoint can affect their
                # mutual strongest choice. Other edges remain fixed in known.
                endpoints = {a, b}
                need = [
                    e for e in examples if any(p.a in endpoints for p in e.positions)
                ]
                if expand(need, earlier).get(a) == b:
                    raise ValueError("Earlier pass already resolved this link")
                yield (
                    h,
                    t,
                    a,
                    b,
                    pages(need, a, b, earlier),
                    pages(need, a, b, known),
                    pages(need, b, a, earlier),
                    pages(need, b, a, known),
                    essential(need, a, b, known, latest),
                )
            known.update(new)


def inspect(source: Path) -> None:
    """Use only aligned training records, then save counts without raw examples."""
    examples = list(cases(source))
    with (source / "dependencies.tsv").open("w", encoding="utf-8") as out:
        print(
            "divide",
            "mask",
            "pass",
            "a",
            "b",
            "before_ab",
            "after_ab",
            "before_ba",
            "after_ba",
            "essential",
            sep="\t",
            file=out,
        )
        for d in FRACTIONS:
            folder = source if d == 1 else source / str(d)
            local = examples if d == 1 else [e for e in examples if sample(e.page, d)]
            for row in bridges(folder, local):
                print(d, *row, sep="\t", file=out)
    alphabet = Alphabet(source)
    with (source / "orientation.tsv").open("w", encoding="utf-8") as out:
        print(
            "a",
            "b",
            "pages",
            "total",
            "first",
            "last",
            "start",
            "end",
            "rare",
            sep="\t",
            file=out,
        )
        for a, b in sorted(alphabet.link.items()):
            print(
                a,
                b,
                alphabet.edits[a][b],
                *alphabet.positions[a],
                alphabet.mark(a),
                int(alphabet.end(a)),
                int(alphabet.rare(a)),
                sep="\t",
                file=out,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=tuple(BASE))
    args = parser.parse_args()
    inspect(BASE[args.role])
