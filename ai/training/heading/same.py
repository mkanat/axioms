"""Give both routes to the next heading the identical opening column and fallback."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.heading.feedback import linked
from ai.training.heading.mirror import Table, following, sources
from ai.training.heading.validation import WORK
from ai.training.heading.writer import DIRECT, LINE, MINIMUM, Opening, Writer, best

if TYPE_CHECKING:
    from ai.training.heading.mirror import Column
    from ai.training.heading.writer import Words

METHODS = ("here", "next")


class Reading(NamedTuple):
    """Use the inferred name alone, with the lead, or use the column directly."""

    heading: int
    alone: int
    via: int
    direct: int


def rank(row: Column, *, after: bool) -> tuple[float, int, int, int]:
    """Use the ordinary training share and tie breakers in both directions."""
    _, support, n = row.choice(after=after)
    return support / n, n, -row.cue, -row.origin


def compare(w: Writer, t: Table, q: Opening, body: Words) -> dict[str, Reading]:
    """Require a column with support for both decisions using only visible evidence."""
    eligible = [
        row
        for row in sources(t, q, w.origins(body))["paired"]
        if row.total - row.ends >= MINIMUM and row.here and row.after
    ]
    if not eligible:
        return {}
    result = {}
    for method in METHODS:
        row = max(eligible, key=lambda r: rank(r, after=method == "next"))
        h = row.here
        single = best(w.align(DIRECT, h).base, LINE).code
        result[method] = Reading(h, single, following(w, q, h), row.after)
    return result


def write(split: str) -> None:
    """Keep this diagnostic independent of the revealed headings and later text."""
    w, t = Writer(), Table()
    with (
        (WORK / f"mirror.{split}.jsonl").open(encoding="utf-8") as src,
        (WORK / f"same.{split}.jsonl").open("w", encoding="utf-8") as out,
    ):
        for row in src:
            page, cut, q, body, _ = json.loads(row)
            prompt = Opening(tuple(q[0]), tuple(q[1]), q[2], q[3])
            result = compare(w, t, prompt, tuple(body))
            out.write(json.dumps([page, cut, result], separators=(",", ":")) + "\n")


def tally(split: str) -> None:
    """For both methods default to the same old continuation without B."""
    w = Writer()
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    pages: dict[str, Counter[str]] = defaultdict(Counter)
    with (WORK / f"same.{split}.jsonl").open(encoding="utf-8") as rows:
        for row, (t, u, _, answers) in zip(rows, linked(w, split), strict=True):
            page, cut, outputs = json.loads(row)
            if (page, cut) != (t.page, t.cut):
                raise ValueError("Different prompts")
            match = u.outcome.line
            if not match:
                continue
            if not outputs:
                counts["default"]["n"] += 1
                counts["default"]["exact"] += w.heads[answers["old"].via] == match
                continue
            for method, values in outputs.items():
                scores = marks(w, Reading(*values), t.outcome.line, match)
                totals = counts[method]
                totals.update(scores)
                pages[method][t.page] += scores["via"] - scores["direct"]
                if not (t.outcome.repeated_span or u.outcome.repeated_span):
                    counts[method + "_fresh"].update(scores)
    for label, table in counts.items():
        print(label, dict(table))
    for key, results in pages.items():
        print(key, "pages", dict(Counter((n > 0) - (n < 0) for n in results.values())))


def marks(w: Writer, r: Reading, h: str, j: str) -> dict[str, int]:
    """Count all eligible places, then separate the two cases of getting H right or wrong."""
    correct = w.heads[r.heading] == h
    via = w.heads[r.via] == j
    direct = w.heads[r.direct] == j
    return {
        "n": 1,
        "here": int(correct),
        "alone": int(w.heads[r.alone] == j),
        "via": int(via),
        "direct": int(direct),
        "both_via": int(correct and via),
        "both_direct": int(correct and direct),
        "win": int(via and not direct),
        "loss": int(direct and not via),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    write(args.split)
    tally(args.split)
