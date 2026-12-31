"""Check the ordinary, later-labelled uses in the disjoint internal partition."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.expand.context import INITIALS
from ai.training.initials.expand.continuation import Inherited, Support
from ai.training.initials.expand.internal.collect import LEDGER, catalog, load, raw
from ai.training.initials.expand.internal.source import LIST, partition
from ai.training.initials.expand.pairing import READINGS, pairs
from ai.training.initials.expand.score import EXPAND, NEXT, Measures, Trial
from ai.training.initials.expand.write import Answer, tag

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.expand.align import Groups
    from ai.training.initials.expand.context import Example
    from ai.training.initials.expand.continuation import Counts, Direct, Totals
    from ai.training.initials.expand.pairing import Pair


class Verdict(NamedTuple):
    """Keep every pair and identify cases with symmetric option coverage."""

    score: int
    balanced: bool


def compare(u: Counts, v: Counts, x: str, y: str) -> Verdict:
    """Check the diagonal and the crossed placements on the same two-by-two table."""
    diagonal = int(u[x] > 0) + int(v[y] > 0)
    crossed = int(u[y] > 0) + int(v[x] > 0)
    difference = diagonal - crossed
    return Verdict(int(difference > 0) - int(difference < 0), abs(difference) == 2)


def panels(p: Pair) -> Iterator[str]:
    """Select subsets without consulting any prediction."""
    yield "all"
    if p.a.case.answer.isalpha() and p.b.case.answer.isalpha():
        yield "letters"
    if p.a.case.prompt.local(3) == p.b.case.prompt.local(3):
        yield "same"


def check(
    results: dict[tuple[str, str, str], Counter[Verdict]],
    p: Pair,
    evidence: dict[str, Totals],
) -> None:
    """Compare label assignments and both directions on the same offered positions."""
    for role in READINGS:
        a, b = (t.form() if role == "label" else t.guess.choices[role] for t in p)
        for source, votes in evidence.items():
            verdict = compare(votes[a], votes[b], p.a.case.answer, p.b.case.answer)
            if verdict.score != p.compare(votes, role, 1):
                raise ValueError("Changed comparison rule")
            for panel in panels(p):
                results[(panel, source, role)][verdict] += 1


def recover(
    mask: bytes,
    saved: Iterator[str],
    held: dict[str, list[Example]],
    direct: dict[str, Direct],
    training: Groups,
) -> Iterator[list[Trial]]:
    """Supply the reference reading solely for the diagnostic after scoring."""
    for x in sorted(held):
        roles = Inherited(training.later[x], training.earlier[x])
        forms = Counter(r.spelling.casefold() for r in training.earlier[x])
        order = sorted(forms, key=lambda s: (-forms[s], s))
        group: list[Trial] = []
        for row in held[x]:
            g = Answer(*json.loads(next(saved)))
            if g.tag != tag(row.prompt) or mask[row.page] or not mask[g.page]:
                raise ValueError("Invalid answer")
            name = row.spelling.casefold()
            votes = direct[x].votes(row.prompt).ordinary
            answer = Support(votes, g.followers["plain"]).check(roles.by_name[name])
            t = Trial(
                row,
                g,
                name in forms,
                bool(roles.by_name[name]),
                answer,
                order[int(name == order[0])],
            )
            group.append(t)
        yield group


def report() -> None:
    """Read held-out names after committing the predictions."""
    mask, names = LIST.read_bytes(), catalog()
    main, letters = Measures(), Measures()
    totals: dict[tuple[str, str, str], Counter[Verdict]] = defaultdict(Counter)
    with LEDGER.open(encoding="utf-8") as saved:
        for j in INITIALS:
            training, held = partition(mask, j)
            qs = {x: [r.prompt for r in rows] for x, rows in held.items()}
            direct = raw(j, mask, training, qs)
            tests: list[Pair] = []
            for group in recover(mask, saved, held, direct, training):
                for t in group:
                    main.add(t)
                    if t.case.answer.isalpha():
                        letters.add(t)
                tests.extend(pairs(group))
            required = {p.a.case.prompt.short: [p.a.case.prompt] for p in tests}
            observed = load(j, mask, names, required) if required else {}
            for p in tests:
                x = p.a.case.prompt.short
                inherited = Inherited(training.later[x], training.earlier[x])
                record = observed[x]
                check(
                    totals,
                    p,
                    {
                        "full": record.after(),
                        "back": record.previous,
                        "shift": record.shifted,
                        "repeat": inherited.by_name,
                        "previous": inherited.before,
                    },
                )
            del training, held, qs, observed, direct, tests
        if next(saved, None):
            raise ValueError("Trailing predictions")
    print("expand panel n types pages possible repeat", *EXPAND)
    print("next panel n types pages", *NEXT, "supplied")
    main.report("later")
    letters.report("later-letters")
    print(
        "pair panel source role n original tie crossed strict_original strict_crossed"
    )
    for keys, counts in sorted(totals.items()):
        more, same, less = (
            sum(w for v, w in counts.items() if v.score == d) for d in (1, 0, -1)
        )
        print(
            "pair",
            *keys,
            counts.total(),
            more,
            same,
            less,
            counts[Verdict(1, balanced=True)],
            counts[Verdict(-1, balanced=True)],
        )


if __name__ == "__main__":
    report()
