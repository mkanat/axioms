"""Count paired judgments and the effect of simply rating identical text again."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.prose.free.reading.material import LIMIT, OMITTED, SHORT
from ai.training.prose.free.reading.measure import (
    Pairing,
    Tables,
    collect,
    contrast,
    measures,
    reliability,
    totals,
)
from ai.training.prose.free.reading.packets import WINDOWS

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.reading.design import Panel
    from ai.training.prose.free.reading.measure import Counts
    from ai.training.prose.free.reading.ratings import Ratings
    from ai.training.prose.scale.write.reading.design import Study


def compare(out: Tables, t: Counts, s: Study, p: Panel) -> None:
    """Keep both sides fixed within each independently selected subset."""
    pair = Pairing(p.name, "full", "small", p.cases)
    meta = s.choices
    for w in WINDOWS:
        contrast(out, t, pair, w, "all")
        subsets = {
            "a": [r for r in p.cases if meta[r.q.n].side == "a64"],
            "b": [r for r in p.cases if meta[r.q.n].side == "b64"],
            "different": pair.different(w),
            "neither_author": pair.alternatives(w),
            "shown": [r for r in p.cases if OMITTED not in r.forms["full"].given],
            "clear": [r for r in p.cases if r.clean],
            "wider": [r for r in p.cases if meta[r.q.n].larger > meta[r.q.n].width],
            "unchanged": [
                r for r in p.cases if meta[r.q.n].larger == meta[r.q.n].width
            ],
        }
        if w == LIMIT:
            subsets["seven"] = pair.minimum(SHORT + 1)
            subsets["cap"] = pair.minimum(LIMIT)
            subsets["both_passed"] = [
                r
                for r in p.cases
                if all(
                    t[(p.name, r.q.n, k, SHORT)]["usable"] for k in ("small", "full")
                )
            ]
        for label, cases in subsets.items():
            contrast(out, t, Pairing(p.name, "full", "small", cases), w, label)


def rerate(out: Tables, t: Counts, s: Study, a: Ratings, b: Ratings) -> None:
    """Hold each display constant and compare two pairs of readers on the controls."""
    p = s.repeat.panels[0]
    for r in p.cases:
        for w in WINDOWS:
            k = (p.name, r.q.n, "full", w)
            v = s.repeat.views[k]
            if v != s.main.views[k]:
                raise ValueError(("Display changed", k))
            first = a.judgments[v]
            other = b.judgments[v]
            t[(p.name, r.q.n, "reread", w)] = measures(
                r.forms["full"].answer.at(w), other
            )
            out.add(
                "repeat_codes",
                {
                    "n": r.q.n,
                    "window": w,
                    "a": first[0],
                    "b": first[1],
                    "c": other[0],
                    "d": other[1],
                },
            )
    for w in WINDOWS:
        contrast(out, t, Pairing(p.name, "full", "reread", p.cases), w, "all")


def score(folder: Path, s: Study, a: Ratings, b: Ratings) -> None:
    """Publish article counts, paired directions and checks in tidy tables."""
    out = Tables()
    reliability(out, a)
    t = collect(out, s.main, a)
    for p in s.main.panels:
        totals(out, p, t)
        compare(out, t, s, p)
    rerate(out, t, s, a, b)
    out.save(folder)
    extra = Tables()
    reliability(extra, b)
    extra.save(folder / "repeat")
