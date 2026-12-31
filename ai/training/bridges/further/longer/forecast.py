"""Offer the same new positions under three specific changes of origin."""

from __future__ import annotations

import subprocess
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.bridges.compare import best
from ai.training.bridges.frames import TATOEBA
from ai.training.bridges.further.discover import WORK, Alignment, Group
from ai.training.bridges.further.forecast import Reader, compare, count, observed, place
from ai.training.bridges.further.longer.rows import DIR, PANELS, load
from ai.training.bridges.further.report import Trial
from ai.training.bridges.propose import Offer
from ai.training.bridges.sets import EDGES, read
from ai.training.bridges.tables import PG, SIGNS, Cells, numbers
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from ai.training.bridges.compare import Methods
    from ai.training.bridges.further.forecast import Assignments, Positions
    from ai.training.bridges.further.longer.rows import Case
    from ai.training.bridges.propose import Profile
    from ai.training.bridges.sets import Words


def cases() -> list[Case]:
    """Keep any overlaps across panels and save the alternatives before the draw."""
    return [g for panel in PANELS for g in load(f"{panel}-all")]


def source(name: str, t: Index, keep: set[str]) -> Reader:
    """Reuse the same document boundaries and signed position counter as before."""
    ids = DIR / f"{name}.centers"
    numbers(ids, sorted(t.ids[w] for w in keep if w in t.ids))
    path = TATOEBA if name == "a" else PG
    subprocess.run(
        [
            WORK / "profiles",
            path / "index" / "text",
            ids,
            WORK / f"{name}.starts",
            DIR / f"{name}.cells",
        ],
        check=True,
    )
    return Reader(Cells(DIR, name, t))


def compare_all(
    case: Case,
    roots: list[Words],
    positions: dict[str, Positions],
    b: Profile,
    d: Profile,
) -> Assignments:
    """Compare longer rows and crosses using exactly the same two originals."""
    controls: Methods = defaultdict(dict)
    for i, j in EDGES:
        x, y = case.words[i], case.words[j]
        p = count(positions[x], positions[y], roots)
        for name, value in compare(case.words, (i, j), p, b, d).items():
            controls[name][(i, j)] = value
    return {
        "original": (0,),
        "fixed": (1,),
        "crossed": (2,),
        **{name: best(values) for name, values in controls.items()},
    }


def run() -> None:
    """Freeze all three assignments and all signed offers before using E."""
    rows = cases()
    keep = {w for g in rows for w in g.words}
    roots = read()
    old = {w for root in roots for w in root.words}
    table = Index(PG / "index")
    readers = (
        source("a", Index(TATOEBA / "index"), keep),
        source("b", table, keep),
        source("d100", table, keep),
    )
    positions = observed(keep)
    with (
        (DIR / "predictions.tsv").open("w", encoding="utf-8") as out,
        (DIR / "offers.tsv").open("w", encoding="utf-8") as write,
    ):
        for n, g in enumerate(rows):
            a, b, d = (r.profile(g.words) for r in readers)
            methods = compare_all(g, roots, positions, b, d)
            if not n:
                print(*methods, sep="\t", file=out)
            print(*("".join(map(str, m)) for m in methods.values()), sep="\t", file=out)
            for sign in SIGNS:
                for r in place(n, sign, old.union(g.words), (a, b), d):
                    print(*r, sep="\t", file=write)
    print("words", len(keep), "cases", len(rows), "offers", len(offers()))


def offers() -> list[Offer]:
    """Restore the ranked D offers for the later checks."""
    rows = []
    with (DIR / "offers.tsv").open(encoding="utf-8") as f:
        for line in f:
            n, s, i, k, w, c, b, p = line.split()
            rows.append(
                Offer(int(n), int(s), int(i), int(k), w, int(c), int(b), int(p))
            )
    return rows


def trials() -> dict[Case, Trial]:
    """Use the stored table order for comparing the three possible recipients."""
    choices: dict[int, list[Offer]] = defaultdict(list)
    for r in offers():
        choices[r.group].append(r)
    result = {}
    with (DIR / "predictions.tsv").open(encoding="utf-8") as f:
        names = next(f).split()
        for n, (g, line) in enumerate(zip(cases(), f, strict=True)):
            row = Group(g.words, Alignment(g.frame.group, g.frame.sign))
            methods = {
                name: tuple(map(int, code))
                for name, code in zip(names, line.split(), strict=True)
            }
            result[g] = Trial(row, methods, choices[n])
    return result


if __name__ == "__main__":
    run()
