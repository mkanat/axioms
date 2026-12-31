"""Choose transfers by each interval's complete sequence of Masses, without labels."""

from __future__ import annotations

import argparse
import json
import sys
from itertools import starmap
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.locations.construct import write
from ai.training.revisions.locations.construct.observations import issue
from ai.training.revisions.locations.construct.text import origins

if TYPE_CHECKING:
    from ai.training.revisions.locations.construct.paths import Text
    from ai.training.revisions.locations.construct.text.origins import Window
    from ai.training.revisions.locations.construct.write import Action, Forecast

LOCAL = ("text", "count", "embedded", "ends")
COMBINE = ("first", "gap", "text")
METHODS = ("first", "gap", "whole", *LOCAL, "subset", *(f"train_{k}" for k in COMBINE))


class Response(NamedTuple):
    """Save the exact intervals and all proposed restorations in a fixed order."""

    windows: tuple[Window, ...]
    actions: tuple[Action, ...]
    indexes: tuple[int, ...]

    def choices(self) -> dict[str, Action]:
        """Recover each insertion list without interpreting its correctness."""
        return {k: self.actions[i] for k, i in zip(METHODS, self.indexes, strict=True)}


def promote(
    first: Action, gap: Action, windows: tuple[Window, ...], method: str
) -> Action:
    """Use the first path on agreeing windows and unanimous gap actions elsewhere."""
    retain = {g for g, _ in gap}
    for region in windows:
        if getattr(region, method):
            retain.update(range(region.left, region.right + 1))
    return tuple(edit for edit in first if edit[0] in retain)


def actions(reply: Forecast, windows: tuple[Window, ...], n: int) -> dict[str, Action]:
    """Keep the complete paragraph check separate from the local decisions."""
    original = reply.choices()
    first, gap = original["primary"], original["all_agree"]
    ambiguous = dict(reply.ambiguous)
    expected = tuple((g, body) for g, body in first if g not in ambiguous)
    if gap != expected:
        raise ValueError("Disagreement with saved per-gap readout")
    whole = first if all(w.text for w in windows) else gap
    result = {"first": first, "gap": gap, "whole": whole}
    for name in LOCAL:
        result[name] = promote(first, gap, windows, name)
    if not (set(result["embedded"]) <= set(result["text"]) <= set(result["count"])):
        raise ValueError("Invalid relation between the three interval decisions")
    result["subset"] = first if reply.length == n else ()
    return result


def predict(x: Text, y: Text, reply: Forecast, rejects: set[int]) -> Response:
    """Combine only previously issued training decisions with the new readouts."""
    windows = origins.analyze(x, y, reply)
    choices = actions(reply, windows, len(y))
    for name in COMBINE:
        choices[f"train_{name}"] = tuple(
            (g, body) for g, body in choices[name] if g not in rejects
        )
    variants: dict[Action, int] = {}
    indexes = tuple(
        variants.setdefault(choices[name], len(variants)) for name in METHODS
    )
    return Response(windows, tuple(variants), indexes)


def read(line: str) -> Response:
    """Restore immutable actions and diagnostic indicators."""
    flags, variants, pointers = json.loads(line)
    return Response(
        tuple(starmap(origins.Window, flags)),
        tuple(tuple((g, tuple(words)) for g, words in row) for row in variants),
        tuple(pointers),
    )


def run(source: Path) -> None:
    """Read only the blind integer arrays and the already issued decisions."""
    with source.open(encoding="ascii") as records:
        for line, evidence in zip(sys.stdin, records, strict=True):
            question, answer = line.split("\t")
            x, y = write.inputs(question)
            response = predict(x, y, write.read(answer), issue.read(evidence)["veto"])
            print(json.dumps(response, separators=(",", ":")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("decisions", type=Path)
    run(parser.parse_args().decisions)
