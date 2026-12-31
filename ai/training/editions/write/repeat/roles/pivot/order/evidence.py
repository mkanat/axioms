"""Inspect actual repeated positions and check whether similar agreements occur naturally."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.editions.write.repeat.cases import TRANSFER, Question
from ai.training.editions.write.repeat.roles.pivot.natural import PARTS, Tally, eligible
from ai.training.editions.write.repeat.roles.pivot.order.align import (
    METHODS,
    Match,
    choose,
    positions,
    predict,
    rarity,
)
from ai.training.editions.write.repeat.roles.pivot.order.requests import DATA
from ai.training.editions.write.repeat.roles.pivot.order.run import ARMS
from ai.training.editions.write.repeat.roles.pivot.order.score import sets
from ai.training.editions.write.repeat.roles.pivot.run import Rules
from ai.training.editions.write.repeat.roles.run import compile_tools

if TYPE_CHECKING:
    from ai.training.editions.write.repeat.roles.pivot.order.score import Group
    from ai.training.editions.write.repeat.roles.pivot.origins import Intervals
    from ai.training.editions.write.run import Seq


def equal_intervals(x: Seq, y: Seq, n: int) -> bool:
    """Compare all adjacent strings of n Masses with multiplicity."""
    return Counter(x[i : i + n] for i in range(len(x) - n + 1)) == Counter(
        y[i : i + n] for i in range(len(y) - n + 1)
    )


def illustrate(g: Group, rows: Intervals) -> None:
    """Show the selected positions and the resulting instructions side by side."""
    print(g.subject.key, g.mode, g.subject.start)
    for p in (g.subject, g.obj):
        q = p.a.t.q
        print("modern", *q.x)
        if g.subject.start == "near":
            cuts = positions(q, rows)
            candidates = [
                Match.measure(q, a, b)
                for j, b in enumerate(cuts)
                for a in cuts[:j]
                if a.p != b.p
            ]
            for mode in ("both", "left"):
                most = choose(candidates, mode)
                if not most:
                    print(mode, "no match")
                    continue
                choice = max(candidates, key=lambda a: a.score(mode))
                i, j = q.j - choice.a.d, q.j - choice.b.d
                print(
                    mode,
                    "indices",
                    i,
                    j,
                    "before",
                    *q.x[j - choice.left : j],
                    "between",
                    q.x[i],
                    q.x[j],
                    "after",
                    *q.x[j + 1 : j + 1 + choice.right],
                )
        for trial in p.by_number():
            k = ARMS.index("both")
            if p.start == "near":
                print("given", trial.t.q.prefix[0], "both", *trial.continuation(k))
                if g.mode == "other":
                    print(
                        "given",
                        trial.t.q.prefix[0],
                        "left",
                        *trial.continuation(ARMS.index("left")),
                    )
            elif trial is p.a:
                print("early", *trial.r.answer[k])
    print()


def check(rows: Intervals) -> None:
    """Check how much of each local wording is identical, including multiplicities."""
    counts: Counter[tuple[str, int]] = Counter()
    for g in sets():
        p = g.subject
        if p.start == "near":
            for n in range(1, 6):
                counts[(g.mode, n)] += equal_intervals(p.a.t.q.x, g.obj.a.t.q.x, n)
            if not all(v["left"] == g.later for v in g.locations[:4]):
                print("left miss", p.key, g.mode)
            if p.key == "glass01":
                illustrate(g, rows)
        if p.start == "early" and g.mode == "long" and p.key == "glass01":
            illustrate(g, rows)
    for kind in ("short", "long", "other"):
        print(
            "equal intervals 1 through 5",
            kind,
            *(counts[(kind, i)] for i in range(1, 6)),
        )


def natural(rules: Rules) -> None:
    """Transfer the same selection rules to the earlier single-occurrence check."""
    table = rules.origins
    rows = table.intervals["you"]
    total: Counter[int] = Counter()
    for w, z in rows.forms.items():
        total[z] += table.table.sites[("you", w)].n
    default = total.most_common(1)[0][0]
    rare = rarity(rows)
    print("split rule n selected decided right filled")
    for split in PARTS:
        counts = {method: Tally() for method in METHODS}
        active: Counter[str] = Counter()
        for _, x, y in eligible(split):
            forms = [w for w in y if w in rows.forms]
            if len(forms) != 1:
                continue
            k = x.index("you")
            q = Question(-1, k, -1, 0, x, ())
            outputs = predict(q, rows, rare)
            for method, (guess, pos) in zip(METHODS, outputs, strict=True):
                active[method] += pos >= 0
                counts[method].add(guess, rows.forms[forms[0]], default)
        for name, n in counts.items():
            print(split, name, n.n, active[name], n.decided, n.right, n.filled)


if __name__ == "__main__":
    _, exe = compile_tools(DATA)
    reference = Rules.read(TRANSFER, {"you"}, exe)
    check(reference.origins.intervals["you"])
    natural(reference)
