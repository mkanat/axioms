"""Change the original assignments and examine the direct evidence they left out."""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from statistics import median
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.checks.controls import Replay
from ai.training.bridges.compare import best, credit, edge, partner, transfers
from ai.training.bridges.frames import TATOEBA
from ai.training.bridges.further.assess import items, passages, ratings
from ai.training.bridges.further.confirm import records
from ai.training.bridges.further.discover import WORK, digest, load
from ai.training.bridges.further.prepare import SIZES, stops
from ai.training.bridges.further.report import hits, relation, show, trials
from ai.training.bridges.prefix.index import HERE
from ai.training.bridges.probe import Evidence
from ai.training.bridges.sets import EDGES, ORDERS, read
from ai.training.bridges.tables import PG, SIGNS, Books, Cells
from ai.training.completion.evaluate import key
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.bridges.further.assess import Passage
    from ai.training.bridges.further.discover import Group
    from ai.training.bridges.further.report import Score, Trial
    from ai.training.bridges.probe import Records
    from ai.training.bridges.propose import Offer
    from ai.training.bridges.sets import Link

type Labels = dict[Link, tuple[str, str]]


def projection(g: Group) -> list[int]:
    """Map a pairing number of the second group into the first group's order."""
    p = list(map(int, g.row.order))
    return [
        next(k for k in range(3) if edge(p[0], p[k + 1]) in matching)
        for matching in ORDERS
    ]


class Candidate(NamedTuple):
    """All eligible changes before selecting the groups where the links agree."""

    group: Group
    order: list[int]
    result: Score


class Draw(NamedTuple):
    """One consistent set of 410 original group choices."""

    groups: int
    offers: int
    original: int
    crossed: float
    direct: Fraction

    def margin(self) -> float:
        """Express the advantage in percentage points."""
        return 100 * (self.original - self.crossed) / self.offers


def select(pool: list[Candidate], assign: Sequence[int]) -> Draw:
    """Repeat the selection after assigning different partners to the first words."""
    chosen = attempts = success = other = 0
    direct = Fraction()
    used = set()
    for g, order, score in pool:
        a, b = assign[g.row.first], assign[g.row.second]
        if a < 0 or b < 0 or a != order[b] or used.intersection(g.words):
            continue
        used.update(g.words)
        chosen += 1
        attempts += score.count
        success += score.hits[a]
        other += sum(score.hits) - score.hits[a]
        direct += score.value("neighbors_b")
    return Draw(chosen, attempts, success, other / 2, direct)


def alternative(tests: dict[Group, Trial], ev: Records, sign: int) -> None:
    """Keep the records fixed and re-pair at the previous stage."""
    available = load("agree-all") + load("differ-all")
    pool = [
        Candidate(g, projection(g), hits(tests[g], ev, sign))
        for g in sorted(available, key=lambda t: (digest(t.words, "draw/0/"), t))
    ]
    roots = read()
    target = select(pool, [x.winner for x in roots])
    print(sign, "original", target, target.margin())
    for method in (
        "raw",
        "size_a",
        "size_b",
        "letters",
        "neighbors_a",
        "neighbors_b",
        "reflected_b",
    ):
        choices = [best(t[method]) for t in transfers("main")]
        selected = select(pool, [r[0] if len(r) == 1 else -1 for r in choices])
        fixed = Fraction()
        for g in load("agree"):
            projected = tuple(projection(g)[i] for i in choices[g.row.second])
            success = hits(tests[g], ev, sign).hits
            fixed += (
                credit(choices[g.row.first], success) + credit(projected, success)
            ) / 2
        print(
            sign,
            method,
            "unique",
            sum(len(r) == 1 for r in choices),
            "fixed",
            float(fixed),
            "reselected",
            selected,
        )
    null = [
        select(
            pool, [int(key(f"shuffle/{s}/{i}"), 16) % 3 for i in range(len(roots))]
        ).margin()
        for s in range(1000)
    ]
    print(
        sign,
        "shuffle",
        min(null),
        median(null),
        max(null),
        "reached original",
        sum(x >= target.margin() for x in null),
    )


def wider(t: Index, w: str) -> set[tuple[str, str]]:
    """Retain every actual pair of neighboring Masses without a width limit."""
    code = t.ids.get(w, -1)
    return {
        (t.words[t.text[p - 1]], t.words[t.text[p + 1]]) for p in t.witnesses([code], 1)
    }


def literal(tests: dict[Group, Trial], ev: Records, labels: dict[int, Labels]) -> None:
    """Count broad shared frames in both sources and compare the resulting assignments."""
    a, b = Index(TATOEBA / "index"), Index(HERE)
    compared: list[tuple[int, Trial]] = []
    empty = 0
    count: Counter[bool] = Counter()
    for n, g in enumerate(load("agree")):
        rows = [wider(a, w) | wider(b, w) for w in g.words]
        shares = {
            (i, j): Fraction(len(rows[i] & rows[j]), len(rows[i] | rows[j]))
            for i, j in EDGES
        }
        raw = {(i, j): Fraction(len(rows[i] & rows[j])) for i, j in EDGES}
        direct = {e for e, value in raw.items() if value}
        combined = {
            **tests[g].methods,
            "literal": best(raw),
            "literal_share": best(shares),
        }
        compared.append((n, tests[g]._replace(methods=combined)))
        for e in direct:
            count[e in ORDERS[tests[g].methods["original"][0]]] += 1
        if not direct:
            empty += 1
        if any(all(v[0] in "SC" for v in z) for z in labels[n].values()):
            print("close", n, "direct", sorted(direct))
    print("direct any width", dict(count), "groups with none", empty)
    for sign in SIGNS:
        print(sign, "literal", show(hits(t, ev, sign) for _, t in compared))
    for kind in ("Y", "SC"):
        print(kind, "literal", show(relation(t, labels[n], kind) for n, t in compared))


def displayed(passage: Passage | None, donor: str, r: Offer) -> bool:
    """Check for inadvertent inclusion of the offered placement in a reading."""
    if passage is None:
        return False
    words = passage.text.casefold().split()
    pos = words.index(f"[{donor}]") + r.sign
    return 0 <= pos < len(words) and words[pos] == r.word


def uses(
    tests: dict[Group, Trial], ev: Records, labels: dict[int, Labels], sign: int
) -> None:
    """Compare use-specific grammatical fit with later confirmation."""
    contexts = passages()
    by: Counter[tuple[bool, bool, str]] = Counter()
    supplied = Fraction()
    ties: Counter[int] = Counter()
    overlap = 0
    for n, g in enumerate(load("agree")):
        t = tests[g]
        score = hits(t, ev, sign)
        grammar = relation(t, labels[n], "Y").hits
        top = tuple(i for i, x in enumerate(grammar) if x == max(grammar))
        supplied += credit(top, score.hits)
        ties[len(top)] += 1
        for r in t.selected(sign, "equal"):
            if displayed(contexts.get(g.words[r.donor]), g.words[r.donor], r):
                overlap += 1
                continue
            for k in range(3):
                j = partner(k, r.donor)
                e = edge(r.donor, j)
                if e not in labels[n]:
                    continue
                ok = all(v[1] == "Y" for v in labels[n][e])
                found = ev.get((g.words[j], r.word, sign), Evidence()).books >= 2
                flag = k == t.methods["original"][0]
                by[(flag, ok, "all")] += 1
                by[(flag, ok, "hit")] += int(found)
    print(sign, "conditional", dict(sorted(by.items())), "omitted overlap", overlap)
    print(sign, "supplied", float(supplied), dict(ties))


def witnesses(tests: dict[Group, Trial], ev: Records) -> None:
    """Re-query the index and check how much depends on repeated passages."""
    index = Index(PG / "index")
    books = Books.find(index)
    replay = Replay(index, books._replace(cut=stops(index, books)[100]))
    exposure = Cells(WORK, "d100", index).totals
    for sign in SIGNS:
        windows: Records = {}
        halves: Records = {}
        matched = []
        for g in load("agree"):
            t = tests[g]
            sizes = [exposure[w] for w in g.words]
            if max(sizes) <= 2 * min(sizes):
                matched.append(t)
            for r in t.selected(sign, "equal"):
                for k in range(3):
                    x = g.words[partner(k, r.donor)]
                    term = x, r.word, sign
                    cell = ev.get(term, Evidence())
                    varied, both = replay.support(*term, cell)
                    if varied:
                        windows[term] = cell
                    if both:
                        halves[term] = cell
        print(sign, "exposure", show(hits(t, ev, sign) for t in matched))
        for name, data in (("windows", windows), ("halves", halves)):
            print(sign, name, show(hits(tests[g], data, sign) for g in load("agree")))


def supply(tests: dict[Group, Trial]) -> None:
    """Follow the original balanced offers when D expands and E stays fixed."""
    ev = records("e1000")
    table = Index(PG / "index")
    for size in SIZES[1:]:
        larger = trials(size)
        cells = Cells(WORK, f"d{size}", table)
        for sign in SIGNS:
            counts: Counter[str] = Counter()
            confirmed: Counter[str] = Counter()
            for g in load("agree"):
                t = tests[g]
                rows = larger[g]
                sides = [cells.side(w, sign) for w in g.words]
                same = {(r.donor, r.word) for r in rows.selected(sign, "equal")}
                top = {(r.donor, r.word) for r in rows.selected(sign, "all")}
                for r in t.selected(sign, "equal"):
                    j = partner(t.methods["original"][0], r.donor)
                    key = r.donor, r.word
                    if key in same:
                        reason = "kept"
                    elif r.word in sides[j]:
                        reason = "already with selected recipient"
                    elif sum(r.word in side for side in sides) > 1:
                        reason = "only with another recipient"
                    else:
                        reason = "quota" if key in top else "rank"
                    counts[reason] += 1
                    seen = ev.get((g.words[j], r.word, sign), Evidence())
                    confirmed[reason] += seen.books >= 2
            print(size, sign, "retention", dict(counts), dict(confirmed))


if __name__ == "__main__":
    test = trials(100)
    evidence = records("e100")
    displays = items()
    grades = ratings(displays)
    by_group: dict[int, Labels] = defaultdict(dict)
    for item in displays:
        by_group[item.group][item.edge] = grades[item.label()]
    for d in SIGNS:
        alternative(test, evidence, d)
        uses(test, evidence, by_group, d)
    literal(test, evidence, by_group)
    witnesses(test, evidence)
    supply(test)
