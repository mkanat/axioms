"""Score both the concealed heading and a further continuation from its body."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from itertools import pairwise
from typing import TYPE_CHECKING

from ai.training.heading.mirror import METHODS, Proposal, following
from ai.training.heading.openings import sample
from ai.training.heading.score import records
from ai.training.heading.validation import WORK
from ai.training.heading.writer import Writer

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.heading.openings import Trial
    from ai.training.heading.predict import Proposals

type Rare = dict[str, tuple[int, int]]
type Answers = dict[str, Proposal]
type Change = dict[tuple[str, str], Counter[str]]


def rare(w: Writer, split: str) -> Rare:
    """Read the low-support exact spelling control only after generation."""
    need = {
        t.outcome.line
        for t in sample(w, split)
        if t.outcome.line and t.outcome.line not in w.codes
    }
    result = {}
    with (WORK / "rare.tsv").open(encoding="utf-8") as f:
        for row in f:
            h, n, code, _ = row.split("\t")
            if h in need:
                result[h] = (int(n), int(code))
    return result


class Spelling:
    """Use the first or last word to align the exposed heading with another line."""

    def __init__(self) -> None:
        """Count only the same recognized forms used by the main writer."""
        self.edges: dict[tuple[int, str], Counter[int]] = defaultdict(Counter)
        with (WORK / "heads.tsv").open(encoding="utf-8") as f:
            for row in f:
                code, n, heading = row.split("\t")
                for position in (0, -1):
                    self.edges[(position, heading.split()[position])][int(code)] = int(
                        n
                    )

    def match(self, h: str) -> int:
        """Choose the stronger alignment, returning zero for no overlap."""
        choices = []
        for pos in (0, -1):
            counts = self.edges[(pos, h.split()[pos])]
            if counts:
                code, n = counts.most_common(1)[0]
                choices.append((n / counts.total(), counts.total(), -code))
        return -max(choices, default=(0, 0, 0))[2]


def linked(w: Writer, split: str) -> Iterator[tuple[Trial, Trial, Proposals, Answers]]:
    """Join openings in page order. Verify every visible prompt and old control."""
    with (WORK / f"mirror.{split}.jsonl").open(encoding="utf-8") as f:
        for (t, first), (u, second) in pairwise(records(w, split)):
            if not t.outcome.line:
                continue
            if t.page != u.page or t.cut + t.outcome.gap + 1 != u.cut:
                raise ValueError("Discontinuous record")
            page, cut, q, body, answers = json.loads(next(f))
            if (page, cut, *map(tuple, q[:2]), *q[2:], tuple(body)) != (
                t.page,
                t.cut,
                *t.prompt,
                t.outcome.after,
            ):
                raise ValueError("Wrong prompt")
            proposals = {k: Proposal(*v) for k, v in answers.items()}
            control = proposals["old"]
            if (
                w.heads[control.here] != first["linked"]
                or w.heads[control.direct] != second["lead"]
            ):
                raise ValueError("Mismatched control")
            yield t, u, second, proposals
        if f.read(1):
            raise ValueError("Excess rows")


def panels(t: Trial, u: Trial, counts: Rare) -> Iterator[str]:
    """Score every place, keeping novel and disjoint names in separate panels."""
    h = t.outcome.line
    known = bool(u.prompt.prior)
    unseen = not known and h not in counts
    yield "all"
    yield "first" if not t.prompt.depth else "later"
    yield "known" if known else "unknown"
    if not known:
        yield "absent" if unseen else "rare"
        if not unseen:
            n = counts[h][0]
            yield (
                "once" if n == 1 else "2-3" if n < 4 else "4-15" if n < 16 else "16-31"
            )
    if h[0].isalpha():
        yield "letter"
    origin = {s.casefold() for s in t.outcome.after}
    if origin.isdisjoint(h.casefold().split()):
        yield "disjoint"
        if origin.isdisjoint(u.outcome.line.casefold().split()):
            yield "both_disjoint"
    if not (t.outcome.repeated_span or u.outcome.repeated_span):
        yield "fresh"
        if h[0].isalpha() and unseen:
            yield "fresh_absent_letter"


def accuracy(
    w: Writer,
    example: tuple[Trial, Trial, Proposals, Answers],
    counts: Rare,
    spelling: Spelling,
) -> dict[str, int]:
    """Mark the observed line as exposed only in controls that receive it."""
    t, u, exposed, guesses = example
    h = t.outcome.line
    actual = u.outcome.line
    table = {"n": 1, "alive": int(bool(actual)), "known": int(bool(u.prompt.prior))}
    for method in METHODS:
        p = guesses[method]
        here = w.heads[p.here] == h
        table[method] = int(here)
        if actual:
            table[method + "_via"] = int(w.heads[p.via] == actual)
            table[method + "_direct"] = int(w.heads[p.direct] == actual)
            table[method + "_both"] = int(here and w.heads[p.via] == actual)
    if not actual:
        return table
    similar = u.prompt.prior or spelling.match(h)
    table["mass"] = int(w.heads[following(w, t.prompt, similar)] == actual)
    table["shown"] = int(exposed["linked"] == actual)
    count, code = counts.get(h, (0, 0))
    table["any"] = int((w.heads[code] if code else exposed["linked"]) == actual)
    table["once"] = int(count == 1)
    table["supported"] = int(actual in w.codes)
    return table


def tally(split: str) -> None:
    """Report every answer and changes by distinct page."""
    w = Writer()
    names = rare(w, split)
    edges = Spelling()
    tables: dict[str, Counter[str]] = defaultdict(Counter)
    changes: Change = defaultdict(Counter)
    contrasts = {
        "union": ("old", "paired", "rotated_union"),
        "union_via": (
            "old_via",
            "old_direct",
            "union_direct",
            "rotated_union_via",
            "shown",
        ),
        "paired_via": ("old_via", "old_direct", "paired_direct", "rotate_via", "shown"),
        "any": ("shown",),
    }
    for example in linked(w, split):
        t, u, _, _ = example
        scores = accuracy(w, example, names, edges)
        for panel in panels(t, u, names):
            table = tables[panel]
            table.update(scores)
            if panel not in {"all", "known", "unknown", "absent", "rare"}:
                continue
            for key, controls in contrasts.items():
                if key not in scores:
                    continue
                for control in controls:
                    change = scores[key] - scores[control]
                    label = key + "-" + control
                    changes[(panel, label)][t.page] += change
                    table["won_" + label] += change > 0
                    table["lost_" + label] += change < 0
    for panel, report in tables.items():
        print(panel, dict(report))
    for (panel, control), pages in changes.items():
        signs = Counter((v > 0) - (v < 0) for v in pages.values())
        print(panel, control, "pages", dict(signs))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    tally(parser.parse_args().split)
