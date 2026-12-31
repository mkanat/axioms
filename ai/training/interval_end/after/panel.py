"""Reserve later books, keeping the parent test and repeat outside the new panel."""

from __future__ import annotations

import argparse
import hashlib

from ai.training.corpus.overlap import coverage
from ai.training.interval_end.collect import WORK, books, training
from ai.training.interval_end.overlap import Scan, screened
from ai.training.interval_end.population import selection

DEST = WORK / "after"


def ordered() -> list[str]:
    """Recover the same order from the complete PG training split."""
    pool = [b for part, b, *_ in books() if part == "train"][len(training()) :]
    order = sorted(
        pool,
        key=lambda name: hashlib.sha256(("Interval test/" + name).encode()).digest(),
    )
    if order[:512] != selection("primary") + selection("repeat"):
        raise ValueError("Different book order")
    return order


def group(panel: str) -> list[str]:
    """Use the next complete set of 256 books, plus a separate group if needed."""
    if panel == "dev":
        return screened("dev")
    start = {"next": 512, "later": 768}[panel]
    return ordered()[start : start + 256]


def keep(panel: str) -> list[str]:
    """Apply the fixed long-passage thresholds without replacing excluded books."""
    if panel == "dev":
        return group(panel)
    entries = (DEST / panel / "screen.tsv").read_text(encoding="utf-8").splitlines()
    if [row.split()[0] for row in entries] != group(panel):
        raise ValueError("Incomplete screening")
    return [
        name
        for name, c, m in (r.split() for r in entries)
        if int(c) < 1000 and int(m) < 256
    ]


def audit(panel: str) -> None:
    """Query the parent overlap scanner with every earlier book loaded."""
    reserved = group(panel)
    order = ordered()
    scan = Scan()
    for part, name, *_ in books():
        if part in {"dev", "test"}:
            scan.add(scan.read(name))
    for name in order[: order.index(reserved[0])]:
        scan.add(scan.read(name))
    folder = DEST / panel
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "screen.tsv").open("w", encoding="utf-8") as f:
        for name in reserved:
            words = scan.read(name)
            matches = scan.find([scan.ids.get(w, -1) for w in words])
            print(
                name,
                coverage(matches, 0),
                max((r[2] for r in matches), default=0),
                sep="\t",
                file=f,
                flush=True,
            )
            scan.add(words)
    print(len(keep(panel)), "retained")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("panel", choices=("next", "later"))
    audit(p.parse_args().panel)
