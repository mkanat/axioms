"""Audit the allocation before comparing votes from independent editor readings."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from typing import NamedTuple

from ai.training.simple.mobility.admit import placements
from ai.training.simple.mobility.blind.assess import ALLOWED, FIELDS, decisions
from ai.training.simple.mobility.blind.editors.panel import (
    GROUPS,
    NAMES,
    Item,
    display,
)
from ai.training.simple.mobility.blind.panel import BASE
from ai.training.simple.mobility.positions import addresses, entries
from ai.training.simple.mobility.train import OUT, token_rows

DEST = Path(__file__).resolve().parent


class Assigned(NamedTuple):
    """One item on an anonymous ballot."""

    reader: str
    number: int
    trial: int
    group: str
    page: int
    start: int
    end: int
    method: str
    k: int
    pos: int


type Allocation = dict[int, dict[str, list[Assigned]]]


def allocation(folder: Path) -> Allocation:
    """Confirm each reader saw one choice and every assignment is balanced."""
    data: Allocation = {}
    seen: set[tuple[str, int]] = set()
    with (folder / "key.tsv").open(encoding="utf-8") as f:
        for raw in f:
            name, n, i, group, page, a, b, method, k, pos = raw.rstrip("\n").split("\t")
            if (name, int(n)) in seen:
                raise ValueError("Reused reading number")
            seen.add((name, int(n)))
            rec = Assigned(
                name,
                int(n),
                int(i),
                group,
                int(page),
                int(a),
                int(b),
                method,
                int(k),
                int(pos),
            )
            data.setdefault(rec.trial, {"joint": [], "local": []})[method].append(rec)
    counts: Counter[tuple[str, tuple[str, ...]]] = Counter()
    for pair in data.values():
        both = pair["joint"] + pair["local"]
        if (
            len(pair["joint"]) != 2
            or len(pair["local"]) != 2
            or {r.reader for r in both} != set(NAMES)
        ):
            raise ValueError("Imbalanced question")
        if len({(r.group, r.page, r.start, r.end) for r in both}) != 1:
            raise ValueError("Changed the excerpt")
        counts[(both[0].group, tuple(sorted(r.reader for r in pair["local"])))] += 1
    if set(seen) != {(name, j) for name in NAMES for j in range(1, len(data) + 1)}:
        raise ValueError("Nonconsecutive numbers")
    for group in GROUPS:
        if len({counts[(group, p)] for p in combinations(sorted(NAMES), 2)}) != 1:
            raise ValueError("Unequal group balance")
    return data


def verify(split: str, data: Allocation) -> None:
    """Reconstruct each passage and verify it against the actual sheet."""
    folder = BASE / "editors" / split
    sheets = {
        name: (folder / f"{name}.tsv").read_text(encoding="utf-8").splitlines()
        for name in NAMES
    }
    source, ledger = addresses(split)
    dictionary = entries(OUT / "exchanges.tsv")
    rows = list(token_rows(source))
    offers = {
        (name, p.row): p
        for name, p in placements(ledger.with_suffix(".local") / "changes.tsv")
        if name in {"joint", "local"}
    }
    for group in data.values():
        for pair in group.values():
            for r in pair:
                a = offers[("joint", r.page)]
                b = offers[("local", r.page)]
                item = Item(a, b, r.start, r.end)
                chosen = offers[(r.method, r.page)]
                actual = display(rows[r.page], item, chosen, dictionary)
                if (
                    item.group != r.group
                    or (chosen.k, chosen.i) != (r.k, r.pos)
                    or sheets[r.reader][r.number - 1] != f"{r.number}\t{actual}"
                ):
                    raise ValueError("The displayed passage differs")


def answers(folder: Path, size: int) -> dict[tuple[str, int], str]:
    """Keep every score, including unresolved readings."""
    votes = {}
    for reader in NAMES:
        lines = (folder / f"{reader}.tsv").read_text(encoding="utf-8").splitlines()
        if len(lines) != size:
            raise ValueError(f"Wrong sheet length for {reader}")
        for i, line in enumerate(lines, 1):
            n, code = line.split("\t")
            if (
                i != int(n)
                or len(code) != 3
                or any(c not in opts for c, opts in zip(code, ALLOWED, strict=True))
            ):
                raise ValueError(f"Invalid ballot entry {reader} {n}")
            votes[(reader, i)] = code
    return votes


type Scores = defaultdict[tuple[str, str, str], Counter[tuple[bool, bool]]]


def trials(folder: Path, data: Allocation) -> Scores:
    """Cross the two active edits and mark the first of each repeated pair."""
    votes = answers(folder, len(data))
    totals: Scores = defaultdict(Counter)
    seen: set[tuple[str, int, int]] = set()
    with (folder / "trials.tsv").open("w", encoding="utf-8") as f:
        print(
            "trial",
            "group",
            "article",
            "first",
            "method",
            "entry",
            "position",
            "reader1",
            "reader2",
            "vote1",
            "vote2",
            *FIELDS,
            sep="\t",
            file=f,
        )
        for i, pair in sorted(data.items()):
            group = pair["local"][0].group
            key = (group, pair["local"][0].k, pair["joint"][0].k)
            unique = key not in seen
            seen.add(key)
            outcomes = {}
            for method, (a, b) in pair.items():
                u, v = votes[(a.reader, a.number)], votes[(b.reader, b.number)]
                verdict = decisions(u, v)
                outcomes[method] = verdict
                print(
                    i,
                    group,
                    a.page,
                    int(unique),
                    method,
                    a.k,
                    a.pos,
                    a.reader,
                    b.reader,
                    u,
                    v,
                    *map(int, verdict),
                    sep="\t",
                    file=f,
                )
            for label, left, right in zip(
                FIELDS, outcomes["local"], outcomes["joint"], strict=True
            ):
                totals[(group, "all", label)][(left, right)] += 1
                if unique:
                    totals[(group, "first", label)][(left, right)] += 1
    return totals


def score(folder: Path, data: Allocation) -> None:
    """Count the matched outcomes with all disagreements retained."""
    results = trials(folder, data)
    with (folder / "scores.tsv").open("w", encoding="utf-8") as f:
        print(
            "group",
            "sample",
            "measure",
            "both",
            "local_only",
            "joint_only",
            "neither",
            sep="\t",
            file=f,
        )
        for key, counts in sorted(results.items()):
            print(
                *key,
                counts[(True, True)],
                counts[(True, False)],
                counts[(False, True)],
                counts[(False, False)],
                sep="\t",
                file=f,
            )


if __name__ == "__main__":
    sample = allocation(BASE / "editors" / "reserve")
    verify("reserve", sample)
    score(DEST, sample)
