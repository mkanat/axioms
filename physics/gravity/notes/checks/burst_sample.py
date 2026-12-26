"""Reproduce the count test from the original tables in the working directory.

Run this next to burst_count.py. Source files and assumptions are in
supernovae.md under "How many electrons fit the radio data?".
"""

from __future__ import annotations

import csv
import hashlib
import math
import re
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .burst_count import Assumptions

if TYPE_CHECKING or __package__:
    from .burst_count import PRIMARY, Burst, allowance, comparisons, excess
else:
    from burst_count import PRIMARY, Burst, allowance, comparisons, excess

FILES = {
    "main.tex": "2d0240ccaefb7617cd3bb86d660cf8c09ac885dba4ea8466eb376e4df33c4646",
    "SM_data.tex": "086347488ce5e1d38400059976a32690cba73a4c6cba32d2491202da7c03c302",
    "frbsample_connor0924.csv": "d3458b33864623ec148d08944bea631f440dce8c0bdaf24de2c3fb9c20f93148",
    "main_final.tex": "c79647a35dc71347262f07f6ee98eefe7f87116e7710cafe8dacef3f1f87527c",
}
# NE2025 at 50 kpc, rounded to one decimal like the Wang table.
EXTRA = {
    "20150418A": "210.6",
    "20181119A": "31.2",
    "20190303A": "27.4",
    "20230616A": "21.5",
    "20230702A": "41.5",
    "20230808F": "34.1",
    "20230828A": "49.7",
    "20230918A": "32.0",
    "20230923A": "26.5",
    "20231006B": "49.6",
    "20231102A": "32.4",
    "20231128A": "24.5",
}
EARLIER = {"20190303A", "20191106C"}
LATER = {"20231204A", "20231128A"}
DISPUTED = {"20150418A", "20230808F"}
PHOTO = {"20190614D"}
CUTOFF = 20
SEPARATORS = 7


def lines(name: str) -> list[str]:
    """Read the saved version of a source."""
    raw = Path(name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != FILES[name]:
        raise ValueError(f"Wrong version of {name}")
    return raw.decode().splitlines()


def sample() -> tuple[dict[str, Burst], dict[str, str]]:
    """Remove the exploration sample, keeping the published first reference."""
    seen = {
        x["TNSname"].replace(" ", "").removeprefix("FRB")
        for x in csv.DictReader(lines("frbsample_connor0924.csv"))
    }
    seen.update(("20180924B", "20240304B"))
    disk = EXTRA.copy()
    for line in lines("SM_data.tex"):
        if line.startswith("FRB20"):
            name, _, _, _, _, ism, *_ = line.split("&")
            disk[name[3:].split("\\")[0].strip()] = ism.strip()
    data = {}
    source = {}
    for line in lines("main.tex")[464:619]:
        key, dm, z, cite = (x.strip() for x in line.split("&"))
        name = re.sub(r"FRB|[\s~]", "", key)
        if name in seen:
            continue
        if name in data:
            raise ValueError(f"Repeated ID {name}")
        data[name] = Burst(Q(z), name, Q(dm), Q(disk[name]))
        source[name] = cite.split("{")[1].split("}")[0].split(",")[0]
    print(
        "available, from additional disk calculations",
        len(data),
        len(data.keys() & EXTRA.keys()),
    )
    return data, source


def report(
    label: str,
    rows: list[Burst],
    assumptions: Assumptions = PRIMARY,
    *,
    detail: bool = False,
) -> None:
    """Report first crossing, peak and end of the fixed calculation."""
    path = comparisons(rows, assumptions)
    first = next((j for j, p in enumerate(path, 1) if p.score >= CUTOFF), None)
    stop = max(range(len(path)), key=lambda j: path[j].score)
    print(
        label,
        len(rows),
        first,
        stop + 1,
        f"{float(path[stop].score):.5f}",
        f"{float(path[-1].score):.5f}",
    )
    if detail:
        for i, p in enumerate(path, 1):
            print(i, p.near, p.far, *(f"{float(v):.4f}" for v in p[2:]))


def pair(rows: list[Burst]) -> list[tuple[Burst, Burst]]:
    """Match the extremes, omitting a possible middle row."""
    ordered = sorted(rows)
    return [(lo, ordered[-1 - i]) for i, lo in enumerate(ordered[: len(rows) // 2])]


def peak(pairs: list[tuple[Burst, Burst]], factor: Q = Q(1)) -> Q:
    """Independently score a chosen order, or inflate only the denominator."""
    product = [Q(1)] * 64
    best = Q(0)
    for lo, hi in pairs:
        ratio = excess(lo, hi, PRIMARY) / allowance(hi.z, PRIMARY)
        for j in range(64):
            u = Q(j + 1, 64)
            product[j] *= (1 + min(Q(1), max(Q(-1), ratio * u))) / (1 + u * factor)
        best = max(best, sum(product, Q(0)) / 64)
    return best


def sensitivity(rows: list[Burst], sources: dict[str, str]) -> None:
    """Change host, foreground and distance allowances and grouping."""
    for limits in (
        PRIMARY._replace(host_power=1),
        PRIMARY._replace(host_power=2),
        PRIMARY._replace(background=82),
        PRIMARY._replace(disk_high=Q(2), halo_high=100),
        PRIMARY._replace(ruler_mpc=135),
    ):
        report(str(limits), rows, limits)
    groups: defaultdict[str, list[Burst]] = defaultdict(list)
    for r in rows:
        groups[sources[r.name]].append(r)
    together = [p for group in groups.values() for p in pair(group)]
    together.sort(key=lambda p: (p[1].z - p[0].z, p[1].name), reverse=True)
    print("within first reference", len(together), float(peak(together)))
    for label, group in sorted(groups.items()):
        if len(group) > 1:
            report("without " + label, [r for r in rows if r not in group])
    for column, model in [(5, "NE2001"), (6, "YMW16")]:
        alternative = {}
        for line in lines("main_final.tex"):
            if line.startswith("FRB 20") and line.count("&") >= SEPARATORS:
                fields = line.split("&")
                alternative[fields[0][4:].strip()] = Q(fields[column].strip())
        print("changed disks", sum(r.name in alternative for r in rows))
        report(model, [r._replace(disk=alternative.get(r.name, r.disk)) for r in rows])
    ordered = pair(rows)
    if peak(ordered) != max(p.score for p in comparisons(rows)):
        raise ArithmeticError("Score disagreement")
    for t in Q("1.7659"), Q("1.7660"):
        print("multiply column bound by", float(t), "peak", float(peak(ordered, t)))


def main() -> None:
    """Keep the original calculation and the sensitivity comparisons separate."""
    hbar = 6.62607015e-34 / math.tau
    scale = hbar * 299792458 / (137.035999177 * 9.1093837139e-31 * 1.67262192595e-27)
    print(
        "required N, G at cap",
        (scale / 6.67430e-11) ** 2,
        scale / math.sqrt(PRIMARY.electrons),
    )
    data, sources = sample()
    uncertain = {i for i in data if sources[i] == "Prochaska2025zndo"}
    ids = set(data) - EARLIER - PHOTO - uncertain
    rows = [data[i] for i in sorted(ids)]
    print("case, size, first crossing, peak index, peak, last")
    report("primary", rows, detail=True)
    for label, choice in [
        ("without Keane", ids - {"20150418A"}),
        ("without Hanmer", ids - {"20230808F"}),
        ("neither", ids - DISPUTED),
        ("earlier pulses", ids - LATER | EARLIER),
        ("software assignments", ids | uncertain),
        ("also photometric", ids | uncertain | PHOTO),
    ]:
        report(label, [data[i] for i in sorted(choice)])
    sensitivity(rows, sources)


if __name__ == "__main__":
    main()
