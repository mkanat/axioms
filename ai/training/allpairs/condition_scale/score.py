"""Reuse the original comparisons, plus matched-size transitions."""

from __future__ import annotations

from itertools import combinations

from ai.training.allpairs.condition.run import VIEWS, read
from ai.training.allpairs.condition.score import (
    METHODS,
    Case,
    details,
    paired,
    parse,
    slices,
)

from .prepare import HOME, PANELS, SIZES, TMP
from .run import seal


def cases(size: str, vocab: int) -> dict[tuple[str, str], list[Case]]:
    """Join saved replies to the single label per article."""
    out: dict[tuple[str, str], list[Case]] = {(p, v): [] for p in PANELS for v in VIEWS}
    gold = read(TMP / "gold")
    replies = read(TMP / size)
    if len(replies) != 2 * len(gold):
        raise ValueError("Missing replies")
    for i, line in enumerate(replies):
        name, code = gold[i // 2].split()
        panel = "held" if name.startswith("train") else "test"
        r = parse(line)
        if r.qid != i or r.labels != (8 if i % 2 else 16):
            raise ValueError("Misaligned prompt")
        out[(panel, VIEWS[i % 2])].append(
            Case(r, name, int(code) if int(code) <= vocab else -1)
        )
    return out


def transitions(old: list[Case], new: list[Case], method: str) -> list[int]:
    """Compare the same rule at two training sizes, preserving fallback."""
    wins = losses = gained = lost = changed = 0
    for x, y in zip(old, new, strict=True):
        if x.document != y.document:
            raise ValueError("Misaligned articles")
        a = x.prompt.answer(method)
        b = y.prompt.answer(method)
        gained += bool(b and not a)
        lost += bool(a and not b)
        a = a or x.prompt.near
        b = b or y.prompt.near
        changed += a != b
        wins += b == y.gold and a != x.gold
        losses += a == x.gold and b != y.gold
    return [len(old), gained, lost, changed, wins, losses]


def score() -> None:
    """Verify every forecast before computing the comparisons."""
    if seal() != (HOME / "forecast.sha256").read_text():
        raise ValueError("Changed forecasts or rules")
    sizes = read(TMP / "sizes")
    reports = {
        name: cases(name, int(line.split()[-1]))
        for name, line in zip(SIZES, sizes, strict=True)
    }
    counts = [
        "size panel view slice method baseline n spoke direct hits changed wins losses"
    ]
    summary = ["size panel view metric value"]
    growth = ["small large panel view method n gained lost changed wins losses"]
    for name, study in reports.items():
        for (panel, view), items in study.items():
            key = f"{name} {panel} {view}"
            d = details(items)
            if d["documents"] != d["n"]:
                raise ValueError("Duplicate article")
            for metric, value in d.items():
                summary.append(f"{key} {metric} {value}")
            for label, rows in slices(items):
                pairs = [("full", "one"), ("full", "near")]
                if label == "all":
                    pairs.extend(
                        [
                            ("full", "many"),
                            ("full", "two"),
                            *(
                                (m, "near")
                                for m in METHODS
                                if m not in {"near", "full"}
                            ),
                        ]
                    )
                for m, b in pairs:
                    result = paired(rows, m, b)[:7]
                    counts.append(
                        f"{key} {label} {m} {b} " + " ".join(map(str, result))
                    )
    for small, large in combinations(SIZES, 2):
        for (panel, view), items in reports[small].items():
            for m in METHODS:
                data = transitions(items, reports[large][(panel, view)], m)
                growth.append(
                    f"{small} {large} {panel} {view} {m} " + " ".join(map(str, data))
                )
    for file, lines in (("results", counts), ("details", summary), ("growth", growth)):
        (HOME / f"{file}.tsv").write_text("\n".join(lines).replace(" ", "\t") + "\n")


if __name__ == "__main__":
    score()
