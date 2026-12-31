"""Recount all proposed positions in earlier text before counting new books."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.bridges.frames import TATOEBA
from ai.training.bridges.further.discover import WORK
from ai.training.bridges.further.longer.forecast import cases, offers
from ai.training.bridges.further.longer.rows import DIR
from ai.training.bridges.probe import Evidence, ids
from ai.training.bridges.tables import PG

if TYPE_CHECKING:
    from ai.training.bridges.probe import Records

HERE = Path(__file__).parent


def scan(name: str) -> None:
    """Request all three possible recipients and each original donor."""
    source = TATOEBA if name == "a" else PG
    if name in {"a", "b"}:
        positions = cases()
        pairs = {(x, r.word) for r in offers() for x in positions[r.group].words}
        codes = {w: i for i, w in enumerate(ids(name))}
        with (DIR / f"{name}.queries").open("w", encoding="utf-8") as f:
            for x, y in sorted(pairs):
                if x in codes and y in codes:
                    print(codes[x], codes[y], sep="\t", file=f)
                elif name != "a":
                    raise ValueError("Word missing from books")
        print(name, "requested", len(pairs), flush=True)
    path = DIR / ("a.queries" if name == "a" else "b.queries")
    subprocess.run(
        [
            WORK / "probe",
            source / "index" / "text",
            WORK / f"{name}.starts",
            path,
            "1",
            DIR / f"{name}.probe",
        ],
        check=True,
    )


def records(name: str) -> Records:
    """Restore the nonempty cells, including two witnesses for later tracing."""
    labels = ids(name)
    out = {}
    with (DIR / f"{name}.probe").open(encoding="utf-8") as f:
        for line in f:
            x, y, s, c, _, _, k, p, q = map(int, line.split())
            if c:
                out[(labels[x], labels[y], s)] = Evidence(c, 0, 0, k, p, q)
    return out


def validate() -> None:
    """Allow only the recorded D donor as an earlier witness."""
    rows = cases()
    observations = offers()
    for name in ("a", "b", "d100"):
        scan(name)
        data = records(name)
        for r in observations:
            for i, x in enumerate(rows[r.group].words):
                rec = data.get((x, r.word, r.sign), Evidence())
                if name == "d100" and i == r.donor:
                    if rec.books < 2 or (rec.count, rec.books, rec.first) != (
                        r.count,
                        r.books,
                        r.first,
                    ):
                        raise ValueError("Incorrect D donor")
                elif rec.count:
                    raise ValueError("Earlier evidence for a proposed position")
        print(name, len(observations), "verified", flush=True)


if __name__ == "__main__":
    subprocess.run(
        ["sha256sum", "--quiet", "-c", HERE / "groups.sha256", HERE / "offers.sha256"],
        check=True,
    )
    validate()
    scan("e100")
