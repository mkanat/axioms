"""Repeat the strongest topic tests with displaced pairs and isolated endings."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.beyond.score import (
    changed,
    displays,
    question,
    ratings,
    register,
    rows,
)
from ai.training.beyond.study import OUT, PAIRED, Record
from ai.training.completion.evaluate import key

if TYPE_CHECKING:
    from collections.abc import Iterator

type Pair = tuple[Record, Record]


class Probe(NamedTuple):
    """Track the intended assignment independently of the blinded view."""

    group: str
    arm: str
    batch: int
    text: str
    correct: str
    close: bool
    sources: tuple[Record, ...]


def near(a: Record, b: Record) -> bool:
    """Exclude even a shared four-letter beginning with the changed Mass."""
    stems = {x[:4] for x in changed(a, b)}
    return any(w[:4] in stems for w in (a.second + " " + b.second).split())


def eligible(panel: str, method: str) -> list[Pair]:
    """Re-use the full original eligibility rule before making another display."""
    items = rows(panel)[method]
    cases = [
        (a, b)
        for a, b in zip(items[::2], items[1::2], strict=True)
        if question(a, b).text
    ]
    return sorted(cases, key=lambda pair: key(panel + pair[0].case))


def rotate(block: list[Pair]) -> list[Pair]:
    """Use the first nonzero rotation retaining every question."""
    for shift in range(1, len(block)):
        other = block[shift:] + block[:shift]
        if all(
            question(a._replace(second=u.second), b._replace(second=v.second)).text
            for (a, b), (u, v) in zip(block, other, strict=True)
        ):
            return other
    raise ValueError("No eligible rotation")


def singles(group: str, pair: Pair) -> Iterator[Probe]:
    """Send each later sentence to separate readers without its counterpart."""
    a, b = pair
    flip = int(key("single" + question(a, b).text), 16) % 2
    for k, record in enumerate(pair):
        first, second = (
            (a, b) if int(key("order" + record.display), 16) % 2 == 0 else (b, a)
        )
        display = f"{first.prompt}\t{second.prompt}\t{record.second}"
        correct = "S" if first == record else "X"
        yield Probe(
            group, "single", 4 + (k ^ flip), display, correct, near(a, b), (record,)
        )


def displaced(pair: Pair, other: Pair) -> Pair:
    """Reverse the nominal association of half the unrelated endings by hash."""
    a, b = pair
    u, v = other[::-1] if int(key("rotate" + question(a, b).text), 16) % 2 else other
    return a._replace(second=u.second), b._replace(second=v.second)


def probes() -> Iterator[Probe]:
    """Prevent a single reader seeing both versions of a given question."""
    for panel in sorted(PAIRED):
        group = "lead" if panel == "lead" else "original"
        for start, method in ((0, "length"), (2, "position")):
            cases = eligible(panel, method)
            for half in (0, 1):
                block = cases[half::2]
                for (a, b), other in zip(block, rotate(block), strict=True):
                    text, answer = question(a, b)
                    yield Probe(
                        group, method, start + half, text, answer, near(a, b), (a, b)
                    )
                    if method == "length":
                        yield from singles(group, (a, b))
                    c, d = displaced((a, b), other)
                    text, answer = question(c, d)
                    yield Probe(
                        group,
                        method + "-rotated",
                        start + 1 - half,
                        text,
                        answer,
                        near(c, d),
                        (),
                    )


def main(*, blind: bool) -> None:
    """Keep counts on all eligible pairs and after the spelling exclusion."""
    batches: dict[int, dict[str, str]] = defaultdict(dict)
    tests = list(probes())
    known: dict[str, str] = {}
    for probe in tests:
        register(known, probe.text)
        register(batches[probe.batch], probe.text)
    if len(known) != len(tests):
        raise ValueError("Duplicate recheck")
    if blind:
        for batch, content in sorted(batches.items()):
            print(batch, len(content))
            (OUT / f"check{batch}.tsv").write_text(
                "".join(f"{tag}\t{content[tag]}\n" for tag in sorted(content)),
                encoding="utf-8",
            )
        return
    match = ratings("fresh", known)
    whole = ratings("whole", displays()[0])
    report: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for group, arm, _, text, answer, close, sources in tests:
        counts = report[(group, arm)]
        u, v = match[key(text)]
        label = (
            "right" if u == v == answer else ("wrong" if u == v != "?" else "unclear")
        )
        counts["n"] += 1
        counts[label] += 1
        if not close:
            counts["screened"] += 1
            counts[f"screened {label}"] += 1
        if label == "right":
            counts["coherent prompts"] += sum(
                whole[key(r.display)] == ("11111", "11111") for r in sources
            )
    for k, counts in sorted(report.items()):
        print(*k, dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blind", action="store_true")
    main(blind=parser.parse_args().blind)
