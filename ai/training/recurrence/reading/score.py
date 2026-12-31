"""Measure fit, same-reference readings and the effect of using the opening here."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.ledger import SOURCE
from ai.training.recurrence.measure import has
from ai.training.recurrence.novel import exposures
from ai.training.recurrence.reading.deal import GRADES, views
from ai.training.recurrence.reading.panel import WRITERS, N, majority, panel, shapes
from ai.training.recurrence.reading.ratings import ratings

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.reading.panel import Item
    from ai.training.recurrence.reading.ratings import Judgment


class Result(NamedTuple):
    """One measured article, including unresolved readings and short answers."""

    item: Item
    fit: dict[str, Judgment]
    role: dict[str, Judgment]
    new: bool
    repeated: bool
    title: str

    def exact(self, k: str) -> bool:
        """Compare all six positions or stop at a shared End."""
        return self.item.proposals[k] == self.item.t.answer


def checked(data: list[Item], split: str) -> set[int]:
    """Find author uses of X starting here, even if they run past position six."""
    wanted = {i.t.row: i for i in data}
    revisited = set()
    with (SOURCE / f"{split}.txt").open(encoding="utf-8") as f:
        for r, line in enumerate(f):
            if r in wanted:
                i = wanted.pop(r)
                q = i.t.cut
                full = line.casefold().split()
                visible = [
                    j
                    for j in range(7 - i.w)
                    if full[q + j : q + j + i.w] == full[: i.w]
                ]
                if (visible[0] if visible else None) != i.again("author"):
                    raise ValueError("Incorrectly marked author")
                if any(full[j : j + i.w] == full[: i.w] for j in range(q, q + 6)):
                    revisited.add(r)
    if wanted:
        raise ValueError("Missing pages")
    return revisited


def groups(rows: list[Result]) -> Iterator[tuple[str, list[Result]]]:
    """Use the same comparison on each predeclared subset."""
    yield "all", rows
    yield "clear", [r for r in rows if r.item.t.clear]
    yield "flag", [r for r in rows if not r.item.t.clear]
    yield "unseen", [r for r in rows if r.new]
    yield "clear-unseen", [r for r in rows if r.new and r.item.t.clear]
    yield "partial", [r for r in rows if "move" not in r.role]
    yield "hit", [r for r in rows if r.exact("move")]
    yield "miss", [r for r in rows if not r.exact("move")]
    yield "return", [r for r in rows if r.repeated]
    yield "no-return", [r for r in rows if not r.repeated]
    yield (
        "no-return-clear-new-full",
        [
            r
            for r in rows
            if r.new and r.item.t.clear and not r.repeated and "move" in r.role
        ],
    )
    yield (
        "same-width",
        [r for r in rows if r.item.w == r.item.donor_width and "move" in r.role],
    )
    yield "majority", [r for r in rows if majority(r.item.t)]
    yield "other", [r for r in rows if not majority(r.item.t)]
    for title in ("title", "part"):
        yield title, [r for r in rows if r.title == title]
    first = {}
    for r in rows:
        first.setdefault(r.item.t.data["frame"], r)
    yield "one-per-frame", list(first.values())


def counts(rows: list[Result]) -> None:
    """Keep exact wording, local plausibility and violations distinct."""
    for k in WRITERS:
        a = [r.fit["move"] for r in rows]
        b = [r.fit[k] for r in rows]
        pairs = list(zip(a, b, strict=True))
        print(
            k,
            sum(r.exact(k) for r in rows),
            sum(0 in r.item.proposals[k] for r in rows),
            sum(t.formed() for t in b),
            sum(t.accepts() for t in b),
            sum(t.grades[0] == "A" for t in b),
            sum(t.grades[1] == "A" for t in b),
            sum(r.item.proposals[k] != r.item.proposals["move"] for r in rows),
            sum(x.accepts() and not y.accepts() for x, y in pairs),
            sum(y.accepts() and not x.accepts() for x, y in pairs),
        )
    for k in ("move", "author"):
        items = [r for r in rows if k in r.role]
        marked = Counter(r.role[k].common() for r in items)
        natural = Counter(r.role[k].common() for r in items if r.fit[k].accepts())
        order = GRADES["role"] + "?"
        print(
            "roles",
            k,
            len(items),
            *(marked[c] for c in order),
            *(natural[c] for c in order),
        )


def sensitivity(rows: list[Result]) -> None:
    """Remove every article affected by each fit session, one at a time."""
    sessions = {s for r in rows for g in r.fit.values() for s in g.codes}
    for k in WRITERS[1:]:
        delta = []
        for code in sessions:
            remaining = [
                r for r in rows if all(code not in g.codes for g in r.fit.values())
            ]
            delta.append(
                sum(
                    int(r.fit["move"].accepts()) - int(r.fit[k].accepts())
                    for r in remaining
                )
            )
        print("drop-one-session", k, min(delta), max(delta))


def example(r: Result, v: list[str]) -> None:
    """Inspect one complete display and the independently elicited assessments."""
    i = r.item
    print(
        i.page,
        i.t.row,
        i.t.cut,
        "clear",
        i.t.clear,
        "new",
        r.new,
        "repeated",
        r.repeated,
        "widths",
        i.w,
        i.donor_width,
        "step",
        i.h,
        "votes",
        i.t.vote("move").count,
        i.t.data["sites"],
    )
    data = views(i, v, "fit")
    print(data["move"].opening)
    for k, d in data.items():
        print(
            k, r.fit[k].grades, r.role[k].grades if k in r.role else "-", d.continuation
        )


def run(split: str, pages: list[str], *, collect: bool) -> None:
    """Replay every recorded vote, withholding all the authors' later words from selection."""
    data, v = panel(split)
    fit = ratings(data, v, split, "fit", collect=collect)
    role = ratings(data, v, split, "role", collect=collect)
    repeated = checked(data, split)
    seen = exposures(split)
    labels = shapes(data, v, split)
    rows = []
    for i, f, g in zip(data, fit, role, strict=True):
        z = i.proposals["move"]
        new = 0 not in z and seen[z].paragraph < 0 and not has(i.t.visible, z)
        rows.append(Result(i, f, g, new, i.t.row in repeated, labels[i.page]))
    if pages:
        for r in rows:
            if r.item.page in pages:
                example(r, v)
        return
    print(
        "writer exact ended formed accept first second different Move-only other-only"
    )
    print("roles writer marked S L D N X ? +acceptedS L D N X ?")
    for batch, items in (("primary", rows[: N[split]]), ("extra", rows[N[split] :])):
        if items:
            sensitivity(items)
            for kind, group in groups(items):
                if group:
                    print(batch, kind, len(group))
                    counts(group)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=N)
    parser.add_argument("pages", nargs="*")
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    run(args.split, args.pages, collect=args.collect)
