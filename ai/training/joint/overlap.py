"""Measure how much of a new two-blank window occurred in a training row."""

from __future__ import annotations

import json
from collections import defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, TypedDict

from ai.training.joint.run import ROOT, masks

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.joint.run import Triple

type Window = tuple[str, ...]
METHODS = ("rows", "update", "fixed", "aligned")


class Result(TypedDict):
    """Relevant fields of the original JSON trial, with ties represented as lists."""

    doc: str
    line: int
    index: int
    frame: list[str]
    answer: list[str]
    choices: dict[str, list[list[str]]]
    corroborated: bool
    repeated: bool


def frame(w: Window) -> Triple:
    """Keep only the visible Masses."""
    return w[0], w[2] if len(w) == 5 else "", w[-1]


def matches(
    train: Iterable[str], windows: set[Window], d: int
) -> tuple[set[Window], set[Triple]]:
    """Check contiguous spans and possible frames, always within a single row."""
    wanted = {s for w in windows for s in (w, w[1:], w[:-1], w[1:-1])}
    frames = {frame(w) for w in windows}
    seen: set[Window] = set()
    possible: set[Triple] = set()
    for line in train:
        words = line.casefold().split()
        for size in (d + 1, d + 2, d + 3):
            for i in range(len(words) - size + 1):
                span = tuple(words[i : i + size])
                if span in wanted:
                    seen.add(span)
                if size == d + 3 and span[1].isalpha() and span[-2].isalpha():
                    visible = frame(span)
                    if visible in frames:
                        possible.add(visible)
    return seen, possible


def score(result: Result, method: str) -> Fraction:
    """Exact pair credit, including ties and abstentions."""
    winners = result["choices"][method]
    return Fraction(1, len(winners)) if result["answer"] in winners else Fraction()


def report(corpus: str, d: int) -> None:
    """Cross-check saved predictions against the source masks and rescore subsets."""
    folder = ROOT / corpus
    cases: list[tuple[Window, Result]] = []
    path = ROOT / "joint" / f"{corpus}-test-{d}.jsonl"
    with path.open(encoding="utf-8") as results:
        for raw, (doc, line, pos, w) in zip(
            results, masks(folder / "test.tsv", d), strict=True
        ):
            result: Result = json.loads(raw)
            if (
                (doc, line, pos) != (result["doc"], result["line"], result["index"])
                or list(frame(w)) != result["frame"]
                or [w[1], w[-2]] != result["answer"]
            ):
                raise ValueError("Saved prediction does not match source mask")
            cases.append((w, result))
    with (folder / "train.txt").open(encoding="utf-8") as train:
        seen, possible = matches(train, {w for w, _ in cases}, d)
    groups: dict[str, list[Result]] = defaultdict(list)
    for w, result in cases:
        if (w in seen) != result["repeated"]:
            raise ValueError("Disagreement on full window recovery")
        if frame(w) not in possible:
            groups["new visible frame"].append(result)
        if w in seen:
            continue
        sides = int(w[:-1] in seen) + int(w[1:] in seen)
        groups["new"].append(result)
        groups[f"sides={sides}"].append(result)
        if w[1:-1] not in seen:
            groups["new inner span"].append(result)
            if result["corroborated"]:
                groups["new inner span, witnessed"].append(result)
    print(corpus, d, "subset, cases,", *METHODS)
    for name, trials in sorted(groups.items()):
        scores = [sum(score(t, method) for t in trials) for method in METHODS]
        print(name, len(trials), *(f"{float(s):.2f}" for s in scores), sep="\t")


if __name__ == "__main__":
    for source in ("brown", "books"):
        for distance in (1, 2):
            report(source, distance)
