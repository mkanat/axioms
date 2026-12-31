"""Show the exact origin positions and source pages behind an Aligned score."""

from __future__ import annotations

import argparse
from itertools import combinations
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.check import RECORD
from ai.training.alternates.common import DATA
from ai.training.alternates.terms import registry
from ai.training.corpus.articles.lookup import Articles

if TYPE_CHECKING:
    from ai.training.alternates.contrast import Pair


class Example(NamedTuple):
    """First observation for one assignment of two positions."""

    page: int
    row: int
    at: int


type Profile = dict[tuple[int, int], dict[tuple[int, int], Example]]


def origins(unit: int, internal: set[int], flags: bytes) -> Profile:
    """Reconstruct a spelling's positions from the original frozen sample."""
    positions = (-2, -1, 1, 2)
    table: Profile = {}
    with (DATA / "sample").open("rb") as f:
        f.seek(unit * 64 * RECORD.size)
        for page, row, at, *words in RECORD.iter_unpack(f.read(64 * RECORD.size)):
            for i, j in combinations(range(4), 2):
                a, b = words[i], words[j]
                if (
                    not flags[a]
                    or not flags[b]
                    or a == b
                    or a in internal
                    or b in internal
                ):
                    continue
                key, where = (
                    ((a, b), (positions[i], positions[j]))
                    if a < b
                    else ((b, a), (positions[j], positions[i]))
                )
                table.setdefault(key, {}).setdefault(where, Example(page, row, at))
    return table


def retained(wanted: set[Pair]) -> dict[Pair, int]:
    """Look up the number of spelling occupants for each shared pair."""
    header = Struct("=3I")
    block = (DATA / "near.groups").read_bytes()
    members = {}
    pos = 0
    while pos < len(block):
        a, b, n = header.unpack_from(block, pos)
        if n <= 16 and (a, b) in wanted:
            members[(a, b)] = n
        pos += header.size + n * 8
    if pos != len(block):
        raise ValueError("Incomplete position groups")
    return members


def trace(ids: list[int]) -> None:
    """Show one witness for every shared pair with at least one common position."""
    units = set(ids)
    flags = (DATA / "flags").read_bytes()
    with (DATA / "inventory").open(encoding="ascii") as f:
        profiles = {
            u: origins(u, set(map(int, line.split()[:3])), flags)
            for u, line in enumerate(f)
            if u in units
        }
    groups = list(zip(ids[::2], ids[1::2], strict=True))
    needed = {p for u, v in groups for p in profiles[u].keys() & profiles[v].keys()}
    kept = retained(needed)
    wanted = {i for p in kept for i in p}
    with (DATA / "words").open(encoding="utf-8") as f:
        names = {i: s.rstrip("\n") for i, s in enumerate(f) if i in wanted}
    forms = registry()
    articles = Articles("train")
    for x, y in groups:
        print(x, forms[x].text, "and", y, forms[y].text)
        for key, n in kept.items():
            left, right = profiles[x].get(key, {}), profiles[y].get(key, {})
            where = sorted(left.keys() & right.keys())
            if not where:
                continue
            i, j = where[0]
            print(
                names[key[0]],
                i,
                names[key[1]],
                j,
                n,
                *(
                    (articles.ids[s.page], s.row, s.at)
                    for s in (left[where[0]], right[where[0]])
                ),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pairs", nargs="+", type=int)
    trace(parser.parse_args().pairs)
