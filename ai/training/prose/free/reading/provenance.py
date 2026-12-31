"""After reading, tabulate grades by exact prior appearance of the displayed text."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.prose.free.reading.design import GROUP, verified
from ai.training.prose.free.reading.material import LIMIT, SHORT
from ai.training.prose.free.sample import GROUPS

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.reading.measure import Counts, Tables
    from ai.training.prose.free.reading.packets import Book


def validate_scan(flags: Path, ledgers: Path) -> None:
    """Confirm that the passage search used the issued drafts in this reading."""
    for filename, paths in (
        ("inputs.sha256", [ledgers / group / "issued.sha256" for group in GROUPS]),
        ("results.sha256", [flags]),
    ):
        listed = (flags.parent / filename).read_text(encoding="utf-8").splitlines()
        hashes = {}
        for row in listed:
            digest, path = row.split("  ", 1)
            if path in hashes:
                raise ValueError(("Repeated scan path", path))
            hashes[path] = digest
        for p in paths:
            verified(p, {p.name: hashes[str(p)]})


def witness(row: dict[str, str], *, head: bool) -> str:
    """Classify exact passage availability in training and this visible article."""
    suffix = "6" if head else ""
    t, e, p = (row[c + suffix] for c in ("train", "earlier", "prefix"))
    if {t, e, p} - {"0", "1"}:
        raise ValueError("Missing source indicator")
    article = "1" in {e, p}
    if t == "1":
        return "both" if article else "training"
    return "article" if article else "neither"


def origins(out: Tables, book: Book, values: Counts, flags: Path) -> None:
    """Join the independent whole-passage and first-six scans on the issued keys."""
    expected = {
        (GROUP[p.name], t.q.n, m): (p.name, f.answer)
        for p in book.panels
        if p.name != "cross"
        for t in p.cases
        for m, f in t.forms.items()
        if m != "foreign"
    }
    summary: dict[tuple[str, str, str, str], Counter[str]] = defaultdict(Counter)
    seen: set[tuple[str, int, str]] = set()
    with flags.open(encoding="ascii") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            n, method = int(row["n"]), row["method"]
            key = row["group"], n, method
            if key in seen:
                raise ValueError(("Repeated source row", key))
            item = expected.pop(key, None)
            if item is None:
                continue
            seen.add(key)
            panel, a = item
            length = len(a.words)
            if length != int(row["length"]) or a.stop != row["stop"]:
                raise ValueError(("Source record mismatch", panel, n, method))
            for minimum, tag in (
                (SHORT, "six"),
                (SHORT + 1, "extended"),
                (LIMIT, "full"),
            ):
                if length < minimum:
                    continue
                source = witness(row, head=minimum == SHORT)
                totals = summary[(panel, method, tag, source)]
                totals["articles"] += 1
                totals.update(
                    values[(panel, n, method, SHORT if minimum == SHORT else LIMIT)]
                )
    if expected:
        raise ValueError(("Missing source rows", len(expected)))
    for (panel, method, tag, source), totals in sorted(summary.items()):
        out.add(
            "sources",
            {
                "panel": panel,
                "method": method,
                "span": tag,
                "source": source,
                **totals,
            },
        )
