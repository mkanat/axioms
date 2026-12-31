"""Independently recount every proposed adjacency before opening confirmation books."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.bridges.frames import TATOEBA
from ai.training.bridges.further.discover import WORK
from ai.training.bridges.further.joint.align import DIR
from ai.training.bridges.further.joint.propose import trials
from ai.training.bridges.probe import Evidence, ids
from ai.training.bridges.tables import PG

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.bridges.further.joint.propose import Trial
    from ai.training.bridges.probe import Records

HERE = Path(__file__).parent


def query(name: str, tests: Iterable[Trial]) -> None:
    """Translate all combinations of three candidates and all offers to IDs."""
    pairs = {(x, r.word) for t in tests for r in t.offers for x in t.case.words}
    names = {w: i for i, w in enumerate(ids(name))}
    with (DIR / f"{name}.queries").open("w", encoding="utf-8") as f:
        for x, y in sorted(pairs):
            if x in names and y in names:
                print(names[x], names[y], sep="\t", file=f)
            elif name != "a":
                raise ValueError("An offered word is missing from the index")
    print(name, len(pairs), "requested pairs", flush=True)


def scan(name: str) -> None:
    """Use a separate streaming counter with the original partition limits."""
    src = TATOEBA if name == "a" else PG
    queries = DIR / ("a.queries" if name == "a" else "b.queries")
    subprocess.run(
        [
            WORK / "probe",
            src / "index" / "text",
            WORK / f"{name}.starts",
            queries,
            "1",
            DIR / f"{name}.probe",
        ],
        check=True,
    )


def records(name: str = "e100") -> Records:
    """Recover only nonzero cells including the first two book witnesses."""
    forms = ids(name)
    out = {}
    with (DIR / f"{name}.probe").open(encoding="utf-8") as f:
        for line in f:
            i, j, d, n, _, _, k, p, q = map(int, line.split())
            if n:
                out[(forms[i], forms[j], d)] = Evidence(n, 0, 0, k, p, q)
    return out


def validate(name: str, tests: Iterable[Trial], data: Records) -> None:
    """Require absence everywhere except the sole recorded D donor."""
    checked = 0
    for t in tests:
        for r in t.offers:
            for i, w in enumerate(t.case.words):
                e = data.get((w, r.word, r.sign), Evidence())
                if name == "d100" and r.donor == i:
                    if e.books < 2 or (e.count, e.books, e.first) != (
                        r.count,
                        r.books,
                        r.first,
                    ):
                        raise ValueError("Wrong donor or supporting books")
                elif e.count:
                    raise ValueError("Earlier observation of proposed position")
            checked += 1
    print(name, checked, "verified", flush=True)


if __name__ == "__main__":
    subprocess.run(
        ["sha256sum", "--quiet", "-c", HERE / "groups.sha256", HERE / "offers.sha256"],
        check=True,
    )
    offers = trials()
    for stage in ("a", "b", "d100"):
        if stage != "d100":
            query(stage, offers.values())
        scan(stage)
        validate(stage, offers.values(), records(stage))
    scan("e100")
