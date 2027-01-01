"""Cross support counts with coverage, sampling a distinct A in each cell."""

from __future__ import annotations

import sys
from collections import defaultdict
from functools import cache
from typing import TYPE_CHECKING

from .common import Pair, held, novelty, record, save, table, vocab
from .encode import HERE, WORK, digest
from .outcomes import attach, numbers, write
from .power import design
from .review import ballots

if TYPE_CHECKING:
    from .common import Use

TESTS = 308
COLUMNS = [
    "stage",
    "rep",
    "cell",
    "count_bin",
    "percent_bin",
    "inventory",
    "n",
    "reject_at",
    "power20",
    "power10",
]
REPS = ("near", "full")


@cache
def inventory(rep: str) -> dict[int, list[tuple[Pair, Use]]]:
    """Form a fixed finite set after checking availability of a new frame."""
    result: dict[int, list[tuple[Pair, Use]]] = defaultdict(list)
    masses = vocab()
    uses = held("test")
    for line in (WORK / f"{rep}-grid.tsv").read_text().splitlines()[1:]:
        i, j, cell, left, right, c, _ = map(int, line.split())
        p = Pair(masses[i], masses[j], left, right, c)
        for u in uses.get(p.a, []):
            if novelty(u, p.b) != "seen":
                result[cell].append((p, u))
                break
    for cell, pool in result.items():
        pool.sort(key=lambda t, k=cell: digest(f"candidate-grid/{rep}/{k}/{t[0].a}"))
    return result


@cache
def size(total: int, *, second: bool) -> int:
    """Fix both sample sizes by inventory alone before judging a cell."""
    n = min(total, 100) if not second else size(total, second=False)
    while design(total, n, TESTS, 10 if second else 20)[1] * 10 < 9:
        n = min(total, n + (50 if second else 10))
    return n


def name(rep: str, cell: int) -> str:
    """Encode the representation and recorded band."""
    return f"{rep}-{cell:02}"


def prepare(*, second: bool) -> None:
    """Select by digest and write a separate manifest for each draw."""
    stage = "extra" if second else "grid"
    past = table(HERE / "grid-results.tsv") if second else []
    skip = {name(r["rep"], int(r["cell"])) for r in past if r["verdict"] != "extend"}
    rows = []
    shown: dict[str, str] = {}
    plans = []
    for rep in REPS:
        for cell, pool in sorted(inventory(rep).items()):
            code = name(rep, cell)
            if code in skip:
                continue
            total = len(pool)
            n = size(total, second=second)
            start = size(total, second=False) if second else 0
            k, power = design(total, n, TESTS, 20)
            power10 = design(total, n, TESTS, 10)[1]
            plans.append(
                [
                    stage,
                    rep,
                    cell,
                    cell // 11,
                    min(10 * (cell % 11), 95),
                    total,
                    n,
                    k,
                    round(float(power), 6),
                    round(float(power10), 6),
                ]
            )
            for p, u in pool[start:n]:
                rows.append(record(code, "test", u, p, shown))
    write(stage + "-plan", " ".join(COLUMNS), plans)
    known = {
        r["id"]
        for s in (("first", "pairs", "grid") if second else ("first", "pairs"))
        for r in table(HERE / f"{s}.tsv")
    }
    known.update((HERE / "controls.txt").read_text().split())
    for k in known:
        shown.pop(k, None)
    save(stage, rows, shown, 18 if not second else max(1, (len(shown) + 499) // 500))


def score(*, second: bool) -> None:
    """Report early and final verdicts using the recorded conservative test."""
    stage = "extra" if second else "grid"
    stages = ["first", "pairs", "grid"] + (["extra"] if second else [])
    votes = ballots(*stages)
    cases = attach("grid", votes)
    if second:
        cases += attach("extra", votes)
    out = []
    for plan in table(HERE / f"{stage}-plan.tsv"):
        code = name(plan["rep"], int(plan["cell"]))
        rows = [r for r in cases if r["check"] == code]
        if len(rows) != int(plan["n"]) or len({r["a"] for r in rows}) != len(rows):
            raise ValueError(code)
        _, p, f, u, agree, rate = numbers(rows)
        verdict = "reject" if f >= int(plan["reject_at"]) else "open"
        if (
            verdict == "open"
            and not second
            and size(int(plan["inventory"]), second=True) > len(rows)
        ):
            verdict = "extend"
        out.append([*plan.values(), p, f, u, agree, rate, verdict])
    write(
        stage + "-results",
        " ".join(COLUMNS) + " pass fail uncertain both_fail rate verdict",
        out,
    )
    print(
        stage,
        len(out),
        sum(r[-1] == "reject" for r in out),
        sum(r[-1] == "extend" for r in out),
    )


if __name__ == "__main__":
    if "score" in sys.argv:
        score(second="extra" in sys.argv)
    else:
        prepare(second="extra" in sys.argv)
