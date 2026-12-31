"""Inspect each specific exchange behind the competing recipients."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.bridges.frames import TATOEBA
from ai.training.bridges.further.checks import wider
from ai.training.bridges.further.joint.align import DIR, MAINS, PANELS, load
from ai.training.bridges.further.joint.confirm import records
from ai.training.bridges.further.joint.phrase import collection, continue_from, hits
from ai.training.bridges.further.joint.propose import trials
from ai.training.bridges.further.joint.reading import items, ratings
from ai.training.bridges.further.joint.results import matched
from ai.training.bridges.further.longer.rows import observations
from ai.training.bridges.further.prepare import stops
from ai.training.bridges.further.trace import excerpt
from ai.training.bridges.independent import original
from ai.training.bridges.prefix.index import HERE
from ai.training.bridges.probe import Evidence
from ai.training.bridges.readings import displays
from ai.training.bridges.sets import read
from ai.training.bridges.tables import PG, SIGNS, Books, Cells
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from ai.training.bridges.further.joint.align import Triple
    from ai.training.bridges.further.joint.propose import Trial


def origins(g: Triple, t: Index, books: Books) -> None:
    """Show the original utterances, book counts and reserved separate witnesses."""
    sources = original()
    texts = list(displays())
    roots = read()
    columns = observations()
    print("words", g.words)
    for e in g.origins:
        group = roots[e.group]
        print(
            "A",
            e.group,
            group.pairs(group.winner),
            group.share,
            "different" if e.differs() else "shared",
        )
        for row in sorted(
            {x for r in texts if r.group == e.group for x in (r.first, r.second)}
        ):
            print(*sources[row])
        for w, i, p in zip(g.words, e[2:5], e[5:8], strict=True):
            k = columns[(e.group, e.sign)][w][2]
            print("B", group.words[i], e.sign, w, k, "books", excerpt(t, books, p))


def contexts(g: Triple) -> None:
    """Check direct immediate frames and count distinct signed neighbors in B."""
    a = Index(TATOEBA / "index")
    b = Index(HERE)
    cells = Cells(DIR, "b", b)
    x, y, z = g.words
    previous = wider(a, x) | wider(b, x)
    for w in (y, z):
        same = previous & (wider(a, w) | wider(b, w))
        counts = [len(cells.side(x, d).keys() & cells.side(w, d).keys()) for d in SIGNS]
        print("A+B frames", x, w, len(same), sorted(same)[:3], "B neighbors", counts)


def positions(trial: Trial, sign: int, t: Index, books: Books) -> None:
    """Compare all three candidates under both directions of transfer."""
    ev = records()
    x, y, z = trial.case.words
    print("B,D frequencies", trial.exposure, "votes", trial.votes)
    reverse = {r for pair in matched(trial, sign) for r in pair}
    for r in trial.offers:
        if r.sign != sign:
            continue
        tag = "source" if r.donor == 0 else "matched" if r in reverse else "unmatched"
        print(
            "D",
            tag,
            trial.case.words[r.donor],
            r.word,
            r.books,
            "books",
            excerpt(t, books, r.first),
        )
        for w in (y, z) if r.donor == 0 else (x,):
            hit = ev.get((w, r.word, sign), Evidence())
            print(
                "E",
                w,
                r.word,
                hit.books,
                "books",
                *(excerpt(t, books, p) for p in (hit.first, hit.second) if p),
            )


def writing(
    panel: str, g: Triple, data: dict[Triple, Trial], t: Index, books: Books
) -> None:
    """Compare generated words with the longest exact witnesses from later books."""
    eligible = {
        row.words[0]: pair
        for row in load(panel)
        if (pair := next(matched(data[row], 1), None))
    }
    x = g.words[0]
    if x not in eligible:
        print("No matched first choice for", x)
        return
    start = books.starts[stops(t, books)[100]]
    for i, offer in enumerate(eligible[x]):
        print("donor", g.words[offer.donor], "D", excerpt(t, books, offer.first))
        for rule, words in (
            ("collection", collection(t, offer)),
            ("change", continue_from(eligible, x, i)),
        ):
            counts = hits(t, start, x, words)
            print(
                rule,
                x,
                words,
                [sum(n >= k for n in counts) for k in range(1, len(words) + 1)],
            )
            if counts:
                p = t.witnesses(t.encode((x, words[0])), 2)[counts.index(max(counts))]
                print("E", max(counts), "tokens", excerpt(t, books, p))


def trace(panel: str, number: int, sign: int, *, reading: bool) -> None:
    """Inspect unconfirmed and confirmed placements without changing the samples."""
    group = load(panel)[number]
    t = Index(PG / "index")
    books = Books.find(t)
    origins(group, t, books)
    contexts(group)
    if reading and panel in MAINS:
        votes = ratings()
        with (DIR / "contexts.tsv").open(encoding="utf-8") as rows:
            source = {w: book for w, book, *_ in (line.split() for line in rows)}
        for item in items(panel):
            if item.group == number:
                pair = [source[group.words[j]] for j in item.edge]
                print(
                    "D",
                    item.edge,
                    votes[item.label()],
                    pair[0],
                    item.a,
                    pair[1],
                    item.b,
                )
    data = trials()
    positions(data[group], sign, t, books)
    if sign == 1 and panel in MAINS:
        writing(panel, group, data, t, books)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", type=int)
    parser.add_argument("--panel", choices=PANELS, default="many")
    parser.add_argument("--sign", choices=(-1, 1), type=int, default=1)
    parser.add_argument("--positions-only", action="store_true")
    args = parser.parse_args()
    trace(args.panel, args.number, args.sign, reading=not args.positions_only)
