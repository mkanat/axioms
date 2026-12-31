"""Vary which Masses receive a distinct mark within a case pattern."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.initials.collect import sign
from ai.training.initials.discover import WORK
from ai.training.initials.inventory import BACK, PROJECTIONS, omissions
from ai.training.initials.scan import examples

if TYPE_CHECKING:
    from ai.training.initials.collect import Words

type Markers = dict[str, set[str]]


def marked(prior: Words, skip: set[str]) -> str:
    """Show the same positions as Revised with an alternative selection of marks."""
    return "".join(
        "s" if x in skip and sign(x) != "." else sign(x) for x in prior[-BACK:]
    ).rjust(BACK, "_")


def sets() -> Markers:
    """Compare the four most skipped Masses with groups based on all interior uses."""
    skip = omissions()
    interior = {}
    omitted = {}
    with (WORK / "changes.tsv").open(encoding="utf-8") as f:
        for line in f:
            w, a, b = line.split()
            interior[w] = int(a) + int(b)
            omitted[w] = int(b)
    small = sorted((w for w in skip if sign(w) == "l"), key=lambda w: (-omitted[w], w))
    frequent = set()
    for case in ("l", "U"):
        words = sorted(
            (w for w in interior if sign(w) == case), key=lambda w: (-interior[w], w)
        )
        num = sum(sign(w) == case for w in skip)
        frequent.update(words[:num])
    return {"few": set(small[:4]), "frequent": frequent}


def collect(markers: Markers) -> None:
    """Count all opportunities and tabulate patterns only on observed alignments."""
    counts: dict[str, Counter[str]] = {k: Counter() for k in markers}
    aligned: dict[str, dict[str, Counter[str]]] = {
        k: defaultdict(Counter) for k in markers
    }
    with PROJECTIONS.open(encoding="utf-8") as f:
        for i, (line, e) in enumerate(zip(f, examples("train"), strict=True), 1):
            mask = line.split("\t")[7]
            for name, g in markers.items():
                key = marked(e.prior, g)
                counts[name][key] += 1
                if mask:
                    aligned[name][key][mask] += 1
            if i % 10_000_000 == 0:
                print(i, flush=True)
    for name, rows in aligned.items():
        print(
            name,
            len(markers[name]),
            len(rows),
            counts[name].total(),
            sum(r.total() for r in rows.values()),
        )
        with (WORK / f"{name}.rules").open("w", encoding="utf-8") as f:
            for key, c in sorted(rows.items()):
                best = min(c, key=lambda w: (-c[w], w))
                f.write(f"{key}\t{counts[name][key]}\t{c[best]}\t{best}\n")


if __name__ == "__main__":
    collect({"revised": omissions(), **sets()})
