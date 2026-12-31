"""Carry two independent pairings through signed positions in other books."""

from __future__ import annotations

import argparse
import hashlib
import struct
import subprocess
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.compare import edge
from ai.training.bridges.frames import OUT, TATOEBA, frames
from ai.training.bridges.prefix.index import HERE
from ai.training.bridges.propose import priority
from ai.training.bridges.sets import EDGES, ORDERS, read
from ai.training.bridges.tables import SIGNS, Cells
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

    from ai.training.bridges.sets import Four, Pair, Words
    from ai.training.bridges.tables import Side

WORK = OUT / "further"
PANELS = ("agree", "differ", "fixed")
NARROW = struct.Struct("8I")


def digest(words: Four, salt: str = "") -> bytes:
    """Ignore the correspondence when choosing among possible new uses."""
    return hashlib.sha256((salt + " ".join(sorted(words))).encode()).digest()


class View(NamedTuple):
    """Exclusive neighbors of each original word at one sign."""

    group: int
    sign: int
    cells: list[Side]


class Alignment(NamedTuple):
    """Two groups of origins, or one group and one fixed opposite Mass."""

    first: int
    sign: int
    second: int = -1
    direction: int = 0
    order: str = "0123"
    fixed: int = -1

    def votes(self, groups: list[Words]) -> tuple[int, ...]:
        """Transport the second pair assignment to the order of the first."""
        choice = groups[self.first].winner
        if self.second == -1:
            return (choice,)
        order = [int(i) for i in self.order]
        other = ORDERS[groups[self.second].winner]
        for k, pairs in enumerate(ORDERS):
            if all(edge(order[x], order[y]) in other for x, y in pairs):
                return (choice, k)
        raise ValueError("Invalid assignment")

    def panel(self, groups: list[Words]) -> str:
        """Separate the two hypotheses without consulting later books."""
        if self.second == -1:
            return "fixed"
        a, b = self.votes(groups)
        return "agree" if a == b else "differ"


class Group(NamedTuple):
    """Four candidate words in the first original group's order."""

    words: Four
    row: Alignment


def compile_scanner() -> Path:
    """Build a small utility for exact local frames on the two sources."""
    binary = WORK / "narrow"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            Path(__file__).with_name("narrow.cpp"),
            "-o",
            binary,
        ],
        check=True,
    )
    return binary


def build() -> None:
    """Count every possible occupant in the immediate two-sided frames."""
    binary = compile_scanner()
    for name, folder in (("a", TATOEBA / "index"), ("b", HERE)):
        subprocess.run(
            [binary, folder / "text", WORK / f"{name}.narrow"],
            check=True,
        )


def permitted(
    row: Words, sign: int, a: Cells, b: Cells, eligible: set[str]
) -> list[Side]:
    """Keep a spelling at exactly one origin in B and none in A."""
    past = set().union(*(a.side(w, sign).keys() for w in row.words))
    current = [b.side(w, sign) for w in row.words]
    count = Counter(w for cell in current for w in cell)
    return [
        {
            w: r
            for w, r in cell.items()
            if w in eligible and w not in past and count[w] == 1 and r.books >= 2
        }
        for cell in current
    ]


def views(groups: list[Words], t: Index) -> list[View]:
    """Record all signed opportunities, even in incomplete original groups."""
    initial = {w for g in groups for w in g.words}
    eligible = {
        w
        for i, w in enumerate(t.words)
        if w.isascii()
        and w.isalpha()
        and len(w) >= 3
        and w not in initial
        and t.frequency(i) >= 20
    }
    a = Cells(OUT, "a", Index(TATOEBA / "index"))
    b = Cells(OUT, "b", t)
    found = []
    inventory: set[str] = set()
    total = 0
    with (WORK / "origins.tsv").open("w", encoding="utf-8") as stream:
        for n, g in enumerate(groups):
            for d in SIGNS:
                items = permitted(g, d, a, b, eligible)
                for i, cell in enumerate(items):
                    for w, obs in sorted(cell.items()):
                        inventory.add(w)
                        total += 1
                        print(w, n, d, i, *obs, sep="\t", file=stream)
                if all(items):
                    found.append(View(n, d, items))
    print("eligible spellings", len(eligible), "observed", len(inventory))
    print("all signed positions", total, "full groups and signs", len(found))
    return found


def double(rows: Sequence[View]) -> Iterator[tuple[Alignment, list[set[str]]]]:
    """Find bijections where every new word has two distinct signed witnesses."""
    for (g, d, a), (h, e, b) in combinations(rows, 2):
        if g == h:
            continue
        common = [[x.keys() & y.keys() for y in b] for x in a]
        if not all(any(row) for row in common):
            continue
        for p in permutations(range(4)):
            shared = [common[i][j] for i, j in enumerate(p)]
            if all(shared):
                yield Alignment(g, d, h, e, "".join(map(str, p))), shared


def opposite(t: Index, x: int, y: int, sign: int) -> set[int]:
    """Require the other neighbor of the new word in the very same row."""
    pair = [x, y] if sign == 1 else [y, x]
    shift = 1 if sign == 1 else -2
    return {t.text[p + shift] for p in t.witnesses(pair, 2)}


def fixed(
    rows: Sequence[View], groups: list[Words], t: Index
) -> Iterator[tuple[Alignment, list[set[str]]]]:
    """Match on one additional literal Mass instead of a second assignment."""
    for n, d, sides in rows:
        pool: dict[int, list[set[str]]] = defaultdict(lambda: [set() for _ in range(4)])
        for i, cell in enumerate(sides):
            x = t.ids[groups[n].words[i]]
            for w, _ in sorted(cell.items(), key=priority):
                for h in opposite(t, x, t.ids[w], d):
                    if len(pool[h][i]) < 5:
                        pool[h][i].add(w)
        for h, choices in sorted(pool.items()):
            if all(choices):
                yield Alignment(n, d, fixed=h), choices


def local(path: Path, t: Index, keep: set[str]) -> set[Pair]:
    """Collect just the narrow direct alignments that could disqualify a set."""
    ids = {t.ids[w] for w in keep if w in t.ids}
    found = set()
    for k, _, _, *xs in NARROW.iter_unpack(path.read_bytes()):
        if not 2 <= k <= 5 or any(xs[k:]) or not all(xs[:k]):
            raise ValueError("Bad frame")
        occupants = sorted(t.words[int(x)] for x in xs[:k] if x in ids)
        found.update(combinations(occupants, 2))
    return found


def exclude(t: Index, keep: set[str]) -> set[Pair]:
    """Reject direct short-utterance exchanges and narrow local exchanges."""
    whole = {
        p
        for _, _, terms in frames()
        for p in combinations(sorted(keep.intersection(terms)), 2)
    }
    a = local(WORK / "a.narrow", Index(TATOEBA / "index"), keep)
    b = local(WORK / "b.narrow", t, keep)
    print("blocked pairs", len(whole), len(a), len(b), len(whole | a | b))
    return whole | a | b


def allowed(alternatives: list[set[str]], blocked: set[Pair]) -> Iterator[Four]:
    """Check all six exchanges independently of either proposed grouping."""
    for w, x, y, z in product(*alternatives):
        words = w, x, y, z
        if not any(p in blocked for p in combinations(sorted(words), 2)):
            yield words


def proposals(
    sets: list[tuple[Alignment, list[set[str]]]], blocked: set[Pair]
) -> list[Group]:
    """Keep one proposal per bijection or per sign and group for fixed origins."""
    choices: dict[Alignment, Group] = {}
    for row, xs in sets:
        words = min(allowed(xs, blocked), key=digest, default=None)
        if words is None:
            continue
        key = row._replace(fixed=-1)
        prev = choices.get(key)
        if prev is None or (digest(words), row.fixed) < (
            digest(prev.words),
            prev.row.fixed,
        ):
            choices[key] = Group(words, row)
    return sorted(choices.values())


def disjoint(items: Sequence[Group], seed: int = 0) -> list[Group]:
    """Allow each new word to participate in at most one choice per panel."""
    busy = set()
    selected = []
    for g in sorted(
        items, key=lambda item: (digest(item.words, f"draw/{seed}/"), item)
    ):
        if busy.isdisjoint(g.words):
            busy.update(g.words)
            selected.append(g)
    return selected


def save(label: str, items: Iterable[Group]) -> None:
    """Keep the original group IDs, signs and the four new spellings."""
    with (WORK / f"{label}.tsv").open("w", encoding="utf-8") as stream:
        for words, row in items:
            print(*words, *row, sep="\t", file=stream)


def load(label: str) -> list[Group]:
    """Read the same assignments for the transfer and reader checks."""
    result = []
    with (WORK / f"{label}.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            a, b, c, d, g, s, h, t, p, f = line.split()
            row = Alignment(int(g), int(s), int(h), int(t), p, int(f))
            result.append(Group((a, b, c, d), row))
    return result


def run() -> None:
    """Use only Tatoeba and the first 1,218 books for discovery."""
    t = Index(HERE)
    groups = read()
    rows = views(groups, t)
    two = list(double(rows))
    other = list(fixed(rows, groups, t))
    print("full assignments", len(two), "fixed alignments", len(other))
    keep = {w for _, sets in [*two, *other] for cell in sets for w in cell}
    blocked = exclude(t, keep)
    retained = proposals([*two, *other], blocked)
    for name in PANELS:
        cases = [g for g in retained if g.row.panel(groups) == name]
        picked = disjoint(cases)
        save(f"{name}-all", cases)
        save(name, picked)
        print(name, "available", len(cases), "disjoint", len(picked))
    known = {w for g in retained for w in g.words}
    print(len(known), "new spellings", len(EDGES), "comparisons per group")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true")
    WORK.mkdir(parents=True, exist_ok=True)
    if parser.parse_args().build:
        build()
    run()
