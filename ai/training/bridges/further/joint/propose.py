"""Choose signed D positions and compare the original exchanges with alternatives."""

from __future__ import annotations

import subprocess
from collections import defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.compare import best, partner, transfers
from ai.training.bridges.frames import TATOEBA
from ai.training.bridges.further.discover import WORK
from ai.training.bridges.further.forecast import Reader, place
from ai.training.bridges.further.joint.align import DIR, PANELS, load
from ai.training.bridges.further.longer.rows import observations
from ai.training.bridges.propose import Offer, Profile, letters
from ai.training.bridges.sets import read
from ai.training.bridges.tables import PG, SIGNS, Cells, numbers
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.bridges.compare import Winners
    from ai.training.bridges.further.joint.align import Names, Triple

type Votes = dict[str, int]
type Exposure = tuple[int, int, int, int, int, int]


class Trial(NamedTuple):
    """The three words, B and D counts, assignment preferences and fresh offers."""

    case: Triple
    exposure: Exposure
    votes: Votes
    offers: list[Offer]


def cases() -> list[Triple]:
    """Count a triple shared with a stricter subset only once."""
    return sorted({t for name in PANELS for t in load(name)})


def preference(a: Fraction | int, b: Fraction | int) -> int:
    """Use +1 for the proposal, -1 for the alternative, and zero for a tie."""
    return int(a > b) - int(a < b)


def changed(t: Triple, choices: Sequence[Winners]) -> int:
    """Count the signed difference in supporting exchanges with ties shared."""
    delta = Fraction()
    for h in t.origins:
        if h.differs():
            votes = choices[h.group]
            support = [partner(w, h.anchor) for w in votes]
            delta += Fraction(
                support.count(h.selected) - support.count(h.other), len(votes)
            )
    return preference(delta, 0)


def direct(words: Names, b: Profile, d: Profile) -> Votes:
    """Compare both candidates with the exact same word in two collections."""
    x, y, z = words
    result = {"original": 1, "alternative": -1}
    result["letters"] = preference(
        Fraction(2 * letters(x, y), len(x) + len(y)),
        Fraction(2 * letters(x, z), len(x) + len(z)),
    )
    for name, p in (("b", b), ("d", d)):
        result[f"common_{name}"] = preference(p.totals[1], p.totals[2])
        result[f"size_{name}"] = preference(
            *(p.size(0, i) if min(p.totals[0], p.totals[i]) else 0 for i in (1, 2))
        )
        result[f"neighbors_{name}"] = preference(
            *(p.shared(0, i) if min(p.totals[0], p.totals[i]) else 0 for i in (1, 2))
        )
    return result


def previous(rows: list[Triple]) -> dict[Triple, Votes]:
    """Compute all preferences at the earlier step without consulting D."""
    columns = observations()
    options = transfers("main")
    methods = {
        f"old_{name}": [best(row[name]) for row in options] for name in options[0]
    }
    result = {}
    for g in rows:
        votes = {m: changed(g, rules) for m, rules in methods.items()}
        if votes["old_narrow"] != 1:
            raise ValueError("The earlier assignments disagree")
        y, z = (
            [columns[(h.group, h.sign)][w][2] for h in g.origins] for w in g.words[1:]
        )
        votes["sum_books"] = preference(sum(y), sum(z))
        votes["min_books"] = preference(min(y), min(z))
        result[g] = votes
    return result


def source(name: str, t: Index, keep: set[str]) -> Reader:
    """Use the earlier scanner and partition boundaries on just these words."""
    ids = DIR / f"{name}.centers"
    numbers(ids, sorted(t.ids[w] for w in keep if w in t.ids))
    base = TATOEBA if name == "a" else PG
    subprocess.run(
        [
            WORK / "profiles",
            base / "index" / "text",
            ids,
            WORK / f"{name}.starts",
            DIR / f"{name}.cells",
        ],
        check=True,
    )
    return Reader(Cells(DIR, name, t))


def triple(reader: Reader, words: Names) -> Profile:
    """Keep all signed neighbors and counts, including missing words."""
    return Profile(
        [reader.total.get(w, 0) for w in words],
        {
            s: [reader.side(w, s) if w in reader.total else {} for w in words]
            for s in SIGNS
        },
    )


def run() -> None:
    """Freeze both directions of transfer before examining E."""
    rows = cases()
    keep = {w for t in rows for w in t.words}
    old = {w for g in read() for w in g.words}
    prior = previous(rows)
    books = Index(PG / "index")
    readers = (
        source("a", Index(TATOEBA / "index"), keep),
        source("b", books, keep),
        source("d100", books, keep),
    )
    with (
        (DIR / "choices.tsv").open("w", encoding="utf-8") as out,
        (DIR / "offers.tsv").open("w", encoding="utf-8") as new,
    ):
        for n, t in enumerate(rows):
            a, b, d = (triple(reader, t.words) for reader in readers)
            votes = direct(t.words, b, d) | prior[t]
            if not n:
                print(*votes, sep="\t", file=out)
            print(*b.totals, *d.totals, *votes.values(), sep="\t", file=out)
            for sign in SIGNS:
                for r in place(n, sign, old.union(t.words), (a, b), d):
                    print(*r, sep="\t", file=new)
    print(
        "comparisons",
        len(rows),
        "words",
        len(keep),
        "offers",
        sum(len(t.offers) for t in trials().values()),
    )


def trials() -> dict[Triple, Trial]:
    """Restore attempted and empty sets before confirmation."""
    offers: dict[int, list[Offer]] = defaultdict(list)
    with (DIR / "offers.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            n, s, i, k, w, c, b, p = line.split()
            offers[int(n)].append(
                Offer(int(n), int(s), int(i), int(k), w, int(c), int(b), int(p))
            )
    result = {}
    with (DIR / "choices.tsv").open(encoding="utf-8") as stream:
        methods = next(stream).split()
        for n, (case, line) in enumerate(zip(cases(), stream, strict=True)):
            a, b, c, d, e, f, *prefs = map(int, line.split())
            result[case] = Trial(
                case,
                (a, b, c, d, e, f),
                dict(zip(methods, prefs, strict=True)),
                offers[n],
            )
    return result


if __name__ == "__main__":
    run()
