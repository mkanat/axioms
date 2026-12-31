"""Trace additional paragraph endings back to the original periodic Collection."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.interval_end.open.cycles.audit import read_summary
from ai.training.interval_end.open.cycles.ledger import cases
from ai.training.interval_end.open.cycles.proof import ACTIONS, rotate
from ai.training.interval_end.open.cycles.survey import (
    DEST,
    PANELS,
    Phases,
    read_periods,
)
from ai.training.interval_end.population import document
from ai.training.interval_end.traces import encode

if TYPE_CHECKING:
    from ai.training.interval_end.open.cycles.ledger import Case
    from ai.training.interval_end.open.cycles.proof import Column, Tokens

FIELDS = (
    "n",
    "changed",
    "same",
    "other",
    "open",
    "end",
    "direct_end",
    "supported",
    "used_cycle",
)
type ByPhase = dict[tuple[Tokens, str], Counter[str]]


def count(case: Case, totals: ByPhase, cols: dict[Tokens, Column]) -> None:
    """Attribute a changed path to the particular visible rotation before intervention."""
    if not case.prompt.sample or not case.cycle:
        return
    j, c, _ = case.cycle
    observed = case.support["cycle"]
    if cols.setdefault(c, observed) != observed:
        raise ValueError("Fixed column varies")
    base = case.paths["joint"]
    for name in ACTIONS:
        q = totals[(c, name)]
        result = case.paths[name]
        q["n"] += 1
        q["supported"] += case.support[name].supported
        if result == base:
            continue
        q["changed"] += 1
        if result.period:
            same = rotate(c) == rotate(result.issued[-result.period :])
            q["same" if same else "other"] += 1
        elif result.status() == "end":
            q["end"] += 1
            q["direct_end"] += len(result.issued) == j + 1
            q["used_cycle"] += result == case.paths["cycle"]
        else:
            q["open"] += 1


def save(
    panel: str, totals: ByPhase, cols: dict[Tokens, Column], terms: list[str]
) -> None:
    """Recover all positions and name the largest source of successful endings."""
    folder = DEST / panel
    stats = read_summary(panel)
    by_method: dict[str, Counter[str]] = defaultdict(Counter)
    winners: dict[str, Counter[Tokens]] = defaultdict(Counter)
    with (folder / "sources.tsv").open("w", encoding="utf-8") as out:
        print(
            "type",
            "phase",
            "method",
            "token",
            "hits",
            "total",
            *FIELDS,
            sep="\t",
            file=out,
        )
        for (c, name), q in sorted(totals.items()):
            col = cols[c]
            key = rotate(c)
            print(
                encode(list(key)),
                encode(list(c)),
                name,
                col.token,
                col.hits,
                col.total,
                *(q[k] for k in FIELDS),
                sep="\t",
                file=out,
            )
            by_method[name].update(q)
            winners[name][key] += q["end"]
    for name in ACTIONS:
        checks = stats[("loop", name)]
        if any(
            by_method[name][k] != checks[k]
            for k in ("n", "changed", "same", "other", "open", "end")
        ):
            raise ValueError("Path accounting mismatch")
        print(
            name,
            checks["end"],
            [
                (" ".join(terms[t] for t in c), n)
                for c, n in winners[name].most_common(3)
            ],
        )


def sources(panel: str) -> None:
    """Revisit the full ledger after scoring, keeping only the systematic sample."""
    inventory = (DEST / panel / "requests.tsv").read_text(encoding="utf-8").splitlines()
    table = Index(HERE)
    phases = Phases(read_periods())
    totals: ByPhase = defaultdict(Counter)
    cols: dict[Tokens, Column] = {}
    for s in inventory:
        book, *amounts = s.split()
        for case in cases(
            panel, document(table, book), phases, list(map(int, amounts))
        ):
            count(case, totals, cols)
    save(panel, totals, cols, table.words)


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("panel", choices=("dev", *PANELS))
    sources(cmd.parse_args().panel)
