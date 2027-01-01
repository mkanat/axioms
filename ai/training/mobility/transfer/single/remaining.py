"""Retain the three surviving pairs and test every other eligible Brown use."""

from __future__ import annotations

import sys

from .books import survivor
from .common import held, novelty, record, save, table
from .compare import prior
from .encode import HERE
from .outcomes import attach, numbers, write
from .review import ballots


def prepare() -> None:
    """Omit only the original three uses and reuse identical earlier displays."""
    shown = {}
    rows = []
    original = {
        (r["row"], r["index"])
        for r in table(HERE / "grid.tsv")
        if r["check"] == "near-74"
    }
    for split in ("dev", "test"):
        for p in survivor():
            for u in held(split)[p.a]:
                if split == "test" and (str(u.row), str(u.pos)) in original:
                    continue
                if novelty(u, p.b) == "seen":
                    continue
                rows.append(record("cell", split, u, p, shown))
    for k in prior(("first", "pairs", "grid")):
        shown.pop(k, None)
    save("remaining", rows, shown, 2)


def score() -> None:
    """Tabulate repeated contexts apart from previously designated uses."""
    votes = ballots("first", "pairs", "grid", "remaining")
    items = attach("remaining", votes)
    out = []
    for split in ("all", "dev", "test"):
        for a in ["*", *(p.a for p in survivor())]:
            sub = [
                r
                for r in items
                if (split == "all" or r["split"] == split) and (a == "*" or r["a"] == a)
            ]
            out.append(
                [
                    split,
                    a,
                    *numbers(sub),
                    sum(r["agreed"] == "PP" for r in sub),
                    len({r["doc"] for r in sub}),
                    *numbers([r for r in sub if r["novelty"] == "2"])[:4],
                ]
            )
    write(
        "remaining-results",
        "split a n pass fail uncertain both_fail rate both_pass docs both_n both_p both_f both_u",
        out,
    )


if __name__ == "__main__":
    if "score" in sys.argv:
        score()
    else:
        prepare()
