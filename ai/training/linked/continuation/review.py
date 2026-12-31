"""Blind checks of naturalness and preservation of the earlier utterance."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from itertools import batched
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import number
from ai.training.linked.continuation.evaluate import PRIMARY, read, tags
from ai.training.linked.continuation.fresh import HERE, examples, references
from ai.training.linked.continuation.panel import OUT
from ai.training.linked.questions import utterances

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.linked.continuation.panel import Prompt
    from ai.training.linked.questions import Words


class Display(NamedTuple):
    """Keep the methods and judgments separate from presented text."""

    panel: str
    query: Prompt
    proposal: Words
    control: Words
    exact: bool


def items() -> Iterator[Display]:
    """Choose the first eligible components in a fixed independent ordering."""
    rows = utterances("test")
    trials = sorted(
        read("test", 2, rows), key=lambda t: number("blind " + str(t.source_id))
    )
    used: set[int] = set()
    for group in ("all", "new", "no_apostrophe"):
        for name in ("direct", "indirect"):
            selected = 0
            for t in trials:
                if (
                    t.panel != name
                    or t.group in used
                    or group not in tags(t, Counter())
                ):
                    continue
                used.add(t.group)
                proposal = t.guesses[PRIMARY]
                ref = rows[min(t.targets)].words[2:]
                yield Display(
                    name + "_" + group, t.query, proposal, ref, proposal in t.answers
                )
                selected += 1
                if selected == 30:
                    break
    for (a, ra), (b, rb) in batched(zip(examples(), references(), strict=True), 2):
        for x, y, r in ((a, b, ra), (b, a, rb)):
            yield Display(
                x.name,
                x.text,
                x.guesses[PRIMARY],
                y.guesses[PRIMARY],
                x.guesses[PRIMARY] == r,
            )


def display(i: int, item: Display, side: str) -> tuple[str, str]:
    """Use opaque IDs and vary the order independently in the two files."""
    a, p = item.query
    end = item.proposal if side == "a" else item.control
    text = " ".join(a) + "\t" + " ".join(p + end)
    uid = hashlib.sha256(f"{i} {side} {text}".encode()).hexdigest()[:12]
    return uid, text


def generate() -> None:
    """Save the blind files with no source identifiers or alternative endings."""
    records = list(items())
    for side in ("a", "b"):
        lines = [display(i, t, side) for i, t in enumerate(records)]
        if len({uid for uid, _ in lines}) != len(lines):
            raise ValueError("ID collision")
        path = OUT / f"blind-{side}.tsv"
        path.write_text(
            "".join(f"{k}\t{row}\n" for k, row in sorted(lines)), encoding="utf-8"
        )
        print(path, len(lines))


def score() -> None:
    """Use the more conservative reading in each case."""
    data = (HERE / "judgments.tsv").read_text(encoding="utf-8").splitlines()
    ratings = {k: (int(x), int(y)) for k, x, y in (line.split() for line in data)}
    if len(ratings) != len(data) or {v for row in ratings.values() for v in row} - {
        0,
        1,
        2,
    }:
        raise ValueError("Duplicate or invalid judgments")
    outcomes: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    seen: set[str] = set()
    for i, t in enumerate(items()):
        for side in ("a", "b"):
            uid, _ = display(i, t, side)
            x, y = ratings[uid]
            seen.add(uid)
            totals = outcomes[(t.panel, side)]
            totals["n"] += 1
            totals["agreement"] += x == y
            totals["natural"] += min(x, y) >= 1
            totals["preserves"] += min(x, y) == 2
            totals["exact"] += t.exact
            totals["exact_preserves"] += t.exact and min(x, y) == 2
    if seen != ratings.keys():
        raise ValueError("Changed displays")
    for k, v in outcomes.items():
        print(*k, dict(v))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", action="store_true")
    if parser.parse_args().score:
        score()
    else:
        generate()
