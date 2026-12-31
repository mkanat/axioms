"""Recover the blinded assignments and validate each recorded judgment."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.reading.deal import (
    GRADES,
    ROOT,
    WORK,
    packets,
    render,
    views,
)

if TYPE_CHECKING:
    from ai.training.recurrence.reading.deal import Display
    from ai.training.recurrence.reading.panel import Item


class Judgment(NamedTuple):
    """Two independent elicitation sessions for one presentation."""

    codes: tuple[str, str]
    grades: str

    def accepts(self) -> bool:
        """Require both readers to accept the continuation as natural."""
        return self.grades == "AA"

    def formed(self) -> bool:
        """Require both readers to allow the construction."""
        return all(g in "AM" for g in self.grades)

    def common(self) -> str:
        """Keep disagreements explicit."""
        a, b = self.grades
        return a if a == b else "?"


def gather(rows: list[dict[str, Display]], split: str, kind: str) -> str:
    """Encode local sheet and row numbers along with a digest of the actual display."""
    ledger = []
    for code, tasks in packets(rows, split, kind):
        folder = WORK / split
        if (folder / (code + ".tsv")).read_text(encoding="utf-8") != render(tasks):
            raise ValueError("Original blind task has changed")
        records = (folder / (code + ".votes")).read_text(encoding="utf-8").splitlines()
        for row, t in zip(records, tasks, strict=True):
            number, g = row.split("\t")
            ledger.append(f"{code}\t{number}\t{t.key()}\t{g}\n")
    return "".join(ledger)


def replay(
    rows: list[dict[str, Display]], split: str, kind: str, ledger: str
) -> dict[Display, Judgment]:
    """Check assignments, order, text, count and grade codes."""
    records = iter(ledger.splitlines())
    codes: dict[Display, list[str]] = {}
    values: dict[Display, str] = {}
    for code, tasks in packets(rows, split, kind):
        for i, t in enumerate(tasks, 1):
            letter, k, h, g = next(records, "").split("\t")
            if (
                (letter, k, h) != (code, f"{i:03}", t.key())
                or len(g) != 1
                or g not in GRADES[kind]
            ):
                raise ValueError("Unexpected assignment or invalid grade")
            codes.setdefault(t, []).append(code)
            values[t] = values.get(t, "") + g
    if next(records, None) is not None:
        raise ValueError("Surplus rows")
    results = {}
    for t, (a, b) in codes.items():
        if not a.startswith(kind + "a") or not b.startswith(kind + "b"):
            raise ValueError("Expected two separate assignments")
        results[t] = Judgment((a, b), values[t])
    return results


def ratings(
    data: list[Item], v: list[str], split: str, kind: str, *, collect: bool
) -> list[dict[str, Judgment]]:
    """Read existing votes or collect the original sheets under ignored storage."""
    rows = [views(i, v, kind) for i in data]
    path = ROOT / f"{split}-{kind}.tsv"
    text = gather(rows, split, kind) if collect else path.read_text(encoding="utf-8")
    votes = replay(rows, split, kind, text)
    if collect:
        with path.open("x", encoding="utf-8") as f:
            f.write(text)
    print(
        kind,
        len(votes),
        "displays",
        sum(g.common() != "?" for g in votes.values()),
        "agree",
    )
    print("counts", *sorted(Counter(g.grades for g in votes.values()).items()))
    return [{k: votes[t] for k, t in row.items()} for row in rows]
