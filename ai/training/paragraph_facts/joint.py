"""Count agreement across the two saved, independent kinds of continuation."""

from __future__ import annotations

from collections import Counter, defaultdict

from ai.training.paragraph_facts.career.score import load
from ai.training.paragraph_facts.regions.evaluate import trials


def compare() -> None:
    """Join on both person and article. Do not predict any new words."""
    people = (q for q in trials() if q.initial.cohort == "earlier")
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    for p, q in zip(load(), people, strict=True):
        r = q.initial
        if (p.key, p.page) != (r.code, r.page):
            raise ValueError("The two requests used different records")
        if not all(q.states):
            continue
        a, b = r.first, r.last
        six = (
            (a.name.casefold(), b.name.casefold()) == q.cities.place
            and (a.year, b.year) == q.cities.years
            and tuple(v.chosen().casefold() for v in q.proposals) == q.states
        )
        pairs = (q.states, q.cities.place, q.cities.years, p.target)
        for group, include in (
            ("all", True),
            ("distinct", all(x != y for x, y in pairs)),
        ):
            if not include:
                continue
            c = counts[group]
            c["people"] += 1
            c["headings"] += bool(p.page)
            c["complete"] += bool(q.sentence) and all(p.choice.both)
            c["six"] += six
            c["two"] += p.hit()
            c["eight"] += six and p.hit()
            c["parenthesis"] += six and p.hit("parenthesis")
            c["gain"] += six and p.hit() and not p.hit("parenthesis")
            c["loss"] += six and not p.hit() and p.hit("parenthesis")
    for group, table in counts.items():
        print(group, dict(table))


if __name__ == "__main__":
    compare()
