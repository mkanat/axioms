"""Write all new endings before assembling the two blinded reading tasks."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.beyond.run import Writer
from ai.training.completion.evaluate import key
from ai.training.corpus.encyclopedia import tokenize
from ai.training.interiors.run import OUT, align, sources, topic
from ai.training.interiors.similar import BUDGET, CHECKS, Columns, Opening, choose

if TYPE_CHECKING:
    from ai.training.interiors.run import Change

HERE = Path(__file__).parent
METHODS = (*CHECKS, "unrestricted", "displaced", "source", "row")


class Output(NamedTuple):
    """An ending, its sources and its exact changed positions."""

    body: str
    first: int
    cue: int = -1
    swap: int = -1
    start: int = 0
    length: int = 0

    @classmethod
    def changed(cls, w: Writer, trial: Change) -> Output:
        """Capture the two observations behind the new continuation."""
        return cls(
            w.display(trial.body()),
            trial.source.at,
            trial.cue,
            trial.at,
            trial.start,
            len(trial.replaced),
        )


def prompts() -> list[str]:
    """Check that the pairs change one Mass without changing the last four."""
    result = []
    for line in (HERE / "pairs.tsv").read_text(encoding="utf-8").splitlines():
        a, b = map(tokenize, line.split("\t"))
        x, y = a.split(), b.split()
        changed = [i for i, (p, q) in enumerate(zip(x, y, strict=True)) if p != q]
        if len(changed) != 1 or changed[0] >= len(x) - 4 or not 9 <= len(x) <= 15:
            raise ValueError(f"Invalid pair {a} / {b}")
        result.extend((a, b))
    if len(result) != 80 or len(set(result)) != 80:
        raise ValueError("Missing or duplicate item")
    return result


def shifted(i: int) -> int:
    """Move eleven pairs ahead in the same group and keep the side unchanged."""
    return (i // 40) * 40 + (i + 22) % 40


def generate(w: Writer, cols: Columns, prompt: str, other: str) -> dict[str, Output]:
    """Return a trace for each answer, including the two direct copies."""
    original = w.table.encode(prompt.split())
    replacement = w.table.encode(other.split())
    opening = Opening(original, align(sources(w, original, BUDGET), 1024))
    accepted = choose(w, cols, opening, topic(w, original, BUDGET))
    displaced = choose(w, cols, opening, topic(w, replacement, BUDGET), displaced=True)
    if "both" in displaced:
        accepted["displaced"] = displaced["both"]
    result = {m: Output.changed(w, c) for m, c in accepted.items()}
    if "both" in accepted:
        baseline = accepted["both"].source
        result["source"] = Output(w.display(baseline.words), baseline.at)
    if opening.ends.all:
        first = opening.ends.all[0]
        result["row"] = Output(w.display(first.words), first.at)
    return result


def batch(part: int, step: int) -> None:
    """Use disjoint pairs so several independent processes can share the index."""
    entries = prompts()
    w = Writer.open()
    cols = Columns()
    for i, prompt in enumerate(entries):
        if (i // 2) % step != part:
            continue
        result = generate(w, cols, prompt, entries[shifted(i)])
        case = {"id": key(prompt), "traces": result}
        (OUT / f"trial-{i:02d}.json").write_text(
            json.dumps(case) + "\n", encoding="utf-8"
        )
        print(i, len(result), flush=True)


def read(i: int, prompt: str) -> dict[str, Output]:
    """Reject a stale record from a different opening."""
    trial = json.loads((OUT / f"trial-{i:02d}.json").read_text(encoding="utf-8"))
    if trial["id"] != key(prompt):
        raise ValueError("Changed prompt")
    return {m: Output(*fields) for m, fields in trial["traces"].items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", type=int, default=0)
    parser.add_argument("--step", type=int, default=1)
    args = parser.parse_args()
    batch(args.part, args.step)
