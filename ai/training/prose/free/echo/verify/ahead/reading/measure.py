"""Pair the grades only after every packet and repeated exposure has been checked."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.echo.reading.design import shift
from ai.training.prose.free.reading.material import Answer
from ai.training.prose.free.reading.measure import (
    AXES,
    Tables,
    acceptable,
    measures,
    reliability,
)

if TYPE_CHECKING:
    from ai.training.prose.free.echo.verify.ahead.reading.sample import Comparison
    from ai.training.prose.free.reading.design import Panel, Trial
    from ai.training.prose.free.reading.measure import Values
    from ai.training.prose.free.reading.ratings import Ratings

NAMES = (
    "usable",
    "specific",
    "supported",
    "flow",
    "compatible",
    "topic",
    "repeat_any",
    "repeat_both",
    "C_any",
    "U_any",
    "S_both",
    "reader_a",
    "reader_b",
    "either",
)


class Grades(NamedTuple):
    """The earlier double reading and the separate grade file for this study."""

    earlier: Ratings
    fresh: Ratings


def overlap(out: Tables, g: Grades) -> None:
    """Keep the duplicated exposures separate from the primary comparison."""
    old = g.earlier.judgments
    new = g.fresh.judgments
    common = old.keys() & new.keys()
    for j, label in enumerate(AXES):
        out.add(
            "overlap",
            {
                "axis": label,
                "displays": len(common),
                "same_both": sum(
                    sorted(x[j] for x in old[v]) == sorted(x[j] for x in new[v])
                    for v in common
                ),
            },
        )
    primary = {v: all(map(acceptable, old[v])) for v in common}
    other = {v: all(map(acceptable, new[v])) for v in common}
    out.add(
        "calibration",
        {
            "displays": len(common),
            "earlier_pass": sum(primary.values()),
            "fresh_pass": sum(other.values()),
            "earlier_only": sum(primary[v] and not other[v] for v in common),
            "fresh_only": sum(other[v] and not primary[v] for v in common),
        },
    )


class Reader:
    """Reuse only exact matches of the displayed text and boundary."""

    def __init__(self, study: Comparison, g: Grades) -> None:
        """Keep the original grades even when repeated for the calibration study."""
        self.views = study.selected.views
        self.grades = g.fresh.judgments | g.earlier.judgments
        self.earlier = g.earlier.judgments
        self.reused: Counter[str] = Counter()

    def one(self, panel: str, t: Trial, offset: int) -> dict[str, Values]:
        """Count earlier grades and recover the displayed suffix at this cut."""
        result = {}
        for tag, form in t.forms.items():
            if tag == "author" and offset:
                continue
            view = self.views[(panel, t.q.n, tag, offset)]
            self.reused[tag] += int(view in self.earlier)
            answer = Answer(form.answer.words[offset:], form.answer.stop)
            result[tag] = measures(answer, self.grades[view])
        return result

    def panel(self, out: Tables, p: Panel, *, local: bool) -> None:
        """Retain both directions for each measured property on a common panel."""
        self.reused.clear()
        items = []
        for t in p.cases:
            k = shift(t.forms["hold"].answer, t.forms["ahead"].answer) if local else 0
            items.append(self.one(p.name, t, k))
        label = "local" if local else "whole"
        out.add(
            "coverage",
            {
                "sample": p.name,
                "view": label,
                "openings": p.available,
                "original_repeats": p.distinct,
                "changed": len(items),
                "prior_hold": self.reused["hold"],
                "prior_ahead": self.reused["ahead"],
                "prior_author": self.reused["author"],
            },
        )
        for key in NAMES:
            old = [item["hold"][key] for item in items]
            new = [item["ahead"][key] for item in items]
            out.add(
                "paired",
                {
                    "sample": p.name,
                    "view": label,
                    "property": key,
                    "n": len(items),
                    "hold": sum(old),
                    "ahead": sum(new),
                    "gained": sum(x < y for x, y in zip(old, new, strict=True)),
                    "lost": sum(x > y for x, y in zip(old, new, strict=True)),
                    "author": "-"
                    if local
                    else sum(row["author"][key] for row in items),
                },
            )


def report(study: Comparison, g: Grades) -> Tables:
    """Include agreement on distinct exposures and all concealed checks."""
    out = Tables()
    reader = Reader(study, g)
    for p in study.selected.panels:
        reader.panel(out, p, local=False)
        reader.panel(out, p, local=True)
    reliability(out, g.fresh)
    overlap(out, g)
    return out
