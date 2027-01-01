"""Rerandomize the independent review and compare with the original census."""

from __future__ import annotations

import argparse
import random
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.mobility.transfer.compose.run import (
    JOINT,
    ROOT,
    SINGLES,
    WORK,
    cases,
    judgments,
    report,
)

if TYPE_CHECKING:
    from ai.training.mobility.transfer.compose.run import Case

CHECK = WORK / "check"


def selected(
    test: list[Case], scores: dict[str, str], unanimous: set[str]
) -> tuple[list[Case], list[Case]]:
    """Include all disputed rows, the decisive failure and 40 masked successes."""
    disputed = []
    passed = []
    failed = []
    for c in test:
        if any(c.sentence(m) not in unanimous for m in range(1, 8)):
            disputed.append(c)
        elif all(scores[c.sentence(m)] == "P" for m in SINGLES):
            if all(scores[c.sentence(m)] == "P" for m in JOINT):
                passed.append(c)
            else:
                failed.append(c)
    rng = random.Random(20270103)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Repeatable controls.
    return disputed, [*failed, *rng.sample(passed, 40)]


def inputs(sample: list[Case]) -> dict[str, str]:
    """Assign each reader only one of the seven variants per case."""
    rng = random.Random(20270104)  # ruff: ignore[suspicious-non-cryptographic-random-usage] - Repeatable blinding.
    packs: list[list[str]] = [[] for _ in range(7)]
    seen: set[str] = set()
    for case in sample:
        for pack, m in zip(packs, rng.sample(range(1, 8), 7), strict=True):
            text = case.sentence(m)
            if text not in seen:
                seen.add(text)
                pack.append(text)
    result = {}
    for name, pack in zip("abcdefg", packs, strict=True):
        rng.shuffle(pack)
        for i, text in enumerate(pack, 1):
            result[f"{name}{i:03}"] = text
    return result


def prepare(items: dict[str, str]) -> None:
    """Write fresh reader files."""
    CHECK.mkdir(exist_ok=True, parents=True)
    for name in "abcdefg":
        lines = [f"{k[1:]} {v}\n" for k, v in items.items() if k[0] == name]
        (CHECK / f"{name}.txt").write_text("".join(lines), encoding="utf-8")


def classify(c: Case, scores: dict[str, str]) -> str:
    """Classify outside eligibility, any failure, uncertainty or success."""
    if not all(scores[c.sentence(m)] == "P" for m in SINGLES):
        return "outside"
    changes = {scores[c.sentence(m)] for m in JOINT}
    if "F" in changes:
        return "failed"
    return "uncertain" if "U" in changes else "passed"


def load(items: dict[str, str]) -> tuple[dict[str, str], set[str]]:
    """Use the new adjudicator exactly where the two new readers need one."""
    new_scores = {}
    new_agreed = set()
    for line in (ROOT / "panel.tsv").read_text(encoding="utf-8").splitlines():
        key, x, y, *extra = line.split("\t")
        text = items.pop(key)
        if x == y != "U":
            if extra:
                raise ValueError("Unneeded adjudication")
            score = x
            new_agreed.add(text)
        else:
            score, _ = extra
        if not {score, x, y} <= {"P", "F", "U"}:
            raise ValueError("Invalid decision")
        new_scores[text] = score
    if items:
        raise ValueError("Missing decisions")
    print("Decisive agreements / outputs", len(new_agreed), len(new_scores))
    return new_scores, new_agreed


def compare(rows: list[Case], old: dict[str, str], new: dict[str, str]) -> None:
    """Give a paired transition table on the same source rows."""
    print(Counter((classify(c, old), classify(c, new)) for c in rows))
    print(
        "Same labels",
        sum(
            old[c.sentence(m)] == new[c.sentence(m)] for c in rows for m in range(1, 8)
        ),
        7 * len(rows),
    )
    print(
        "Exact patterns",
        sum(
            all(old[c.sentence(m)] == new[c.sentence(m)] for m in range(1, 8))
            for c in rows
        ),
        len(rows),
    )
    print(
        "Replicated failures",
        [c.number for c in rows if classify(c, old) == classify(c, new) == "failed"],
    )


def main() -> None:
    """Replay the independent review."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    args = parser.parse_args()
    test, dev = cases()
    scores, unanimous = judgments(test, dev)
    disputed, controls = selected(test, scores, unanimous)
    print("Disputed / controls", len(disputed), len(controls))
    items = inputs([*disputed, *controls])
    if args.prepare:
        prepare(items)
        return
    new, agreed = load(items)
    print("Rechecked disputed rows")
    compare(disputed, scores, new)
    print("Masked checks")
    compare(controls, scores, new)
    for group in (disputed, [*disputed, *controls]):
        changed = {c.sentence(m) for c in group for m in range(1, 8)}
        revised = scores | {text: new[text] for text in changed}
        print("Rows replaced", len(group))
        compare(test, scores, revised)
        report(test, revised, (unanimous - changed) | (agreed & changed))


if __name__ == "__main__":
    main()
