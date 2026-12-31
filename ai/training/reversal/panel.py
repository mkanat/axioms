"""Blindly compare sentence rewrites when no proposed phrase occurs in later text."""

from __future__ import annotations

import hashlib
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.reversal.discover import SCRATCH, SPLITS, read, rows
from ai.training.reversal.run import Shift, sources

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.reversal.discover import Rule
    from ai.training.reversal.run import Words

LIMIT = 24
JUDGMENTS = Path(__file__).with_name("judgments.tsv")
type Sentence = tuple[list[str], int]


def digest(text: str) -> str:
    """Order examples without consulting their edits or outcomes."""
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def sentence(row: list[str], at: int) -> Sentence | None:
    """Extract a short sentence containing the proposed phrase."""
    stops = {".", "?", "!"}
    start = at
    while start > 0 and row[start - 1] not in stops:
        start -= 1
    end = at
    while end < len(row) and row[end] not in stops:
        end += 1
    if end < len(row) and 6 <= end - start + 1 <= 40:
        return row[start : end + 1], at - start
    return None


def pool() -> tuple[Rule, dict[Shift, Sentence], set[Shift]]:
    """Take the first eligible sentence per pair."""
    rule, common = read()
    targets: set[Shift] = set()
    with (SCRATCH / "predictions.tsv").open(encoding="utf-8") as saved:
        next(saved)
        selected: set[Shift] = set()
        for raw in saved:
            x, y, forward, _, roles, hits, partial = raw.rstrip().split("\t")
            if forward == "1" and hits == "000" and partial == "0":
                item = Shift(x, tuple(y.split()), forward=True)
                selected.add(item)
                if roles == "1":
                    targets.add(item)
    available: dict[Shift, Sentence] = {}
    for row in rows(SPLITS[1]):
        for item, at, exact in sources(row, rule, common):
            if not exact or item not in selected or item in available:
                continue
            if found := sentence(row, at):
                available[item] = found
    return rule, available, targets


def sample(available: dict[Shift, Sentence]) -> dict[Shift, Sentence]:
    """Order the available pairs by digest separately for each width group."""
    chosen: dict[Shift, Sentence] = {}
    for multi in (False, True):
        group = [s for s in available if (len(s.y) > 1) == multi]
        group.sort(key=lambda s: digest(" ".join((s.x, *s.y))))
        print("Multiple", multi, "eligible", len(group))
        chosen.update({s: available[s] for s in group[:LIMIT]})
    return chosen


def edits(item: Shift, rule: Rule) -> dict[str, Words]:
    """Change only the transferred boundary or the extent of the moving Collection."""
    proposal = item.alternatives(rule)[0]
    options = {"both": proposal, "keep": (rule.p, *proposal)}
    if len(item.y) > 1:
        options["one"] = item.one(rule)
    return options


def blind(
    rule: Rule,
    comparisons: Iterable[tuple[Shift, Sentence, str, dict[str, Words]]],
    filename: str,
) -> dict[str, str]:
    """Save only original and edited sentences in the readers' copy."""
    labels: dict[str, str] = {}
    sheet: dict[str, str] = {}
    for item, (row, at), size, proposals in comparisons:
        end = at + len(item.original(rule))
        if tuple(row[at:end]) != item.original(rule):
            raise ValueError("Source mismatch")
        for method, proposal in proposals.items():
            revised = [*row[:at], *proposal, *row[end:]]
            display = " ".join(row) + "\t" + " ".join(revised)
            key = digest(display)
            if key in sheet:
                raise ValueError("Duplicate display")
            labels[key] = f"{size} {method}"
            sheet[key] = display
    with (SCRATCH / filename).open("w", encoding="utf-8") as panel:
        for key in sorted(sheet):
            print(key, sheet[key], file=panel, sep="\t")
    return labels


def grade(labels: dict[str, str], judgments: Path) -> set[str]:
    """Score the exact sentences shown, requiring agreement for an accepted edit."""
    marks: dict[str, tuple[str, str]] = {}
    for line in judgments.read_text(encoding="utf-8").splitlines():
        key, a, b = line.split("\t")
        if key in marks or not {a, b} <= {"0", "1", "2", "?"}:
            raise ValueError(f"Invalid judgment for {key}")
        marks[key] = a, b
    if marks.keys() != labels.keys():
        raise ValueError("Blind IDs differ from the stored readings")
    for group in sorted(set(labels.values())):
        cases = [marks[key] for key, v in labels.items() if v == group]
        print(
            group,
            len(cases),
            Counter(cases),
            "natural",
            sum({a, b} <= {"1", "2"} for a, b in cases),
            "preserved",
            cases.count(("2", "2")),
        )
    print("Agreement", sum(a == b for a, b in marks.values()), len(marks))
    return {k for k, v in marks.items() if v == ("2", "2")}


if __name__ == "__main__":
    learned, options, supported = pool()
    selected = sample(options)
    methods = blind(
        learned,
        (
            (s, example, "many" if len(s.y) > 1 else "single", edits(s, learned))
            for s, example in selected.items()
        ),
        "blind.tsv",
    )
    if JUDGMENTS.exists():
        accepted = grade(methods, JUDGMENTS)
        for has_roles in (False, True):
            subset = [
                key
                for key, s in zip(
                    (k for k, v in methods.items() if v.endswith(" both")),
                    selected,
                    strict=True,
                )
                if (s in supported) == has_roles
            ]
            print(
                "Both roles", has_roles, len(subset), len(accepted.intersection(subset))
            )
