"""Apply natural cross-page observations to unmarked insertions without answer labels."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.locations.construct import write
from ai.training.revisions.locations.construct.observations.ask import WIDTH

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.locations.construct.write import Action

METHODS = (
    "veto",
    "two",
    "majority",
    "any",
    "wide",
    "agree",
    "changed",
    "reverse",
    "anywhere",
    "mass",
    "seen",
    "unanimous",
)


class Interval(NamedTuple):
    """Keep contraction, retention and spelling counts distinct."""

    n: int
    stay: int
    lost: int
    same: int
    expanded: int
    gone: int
    kept_page: int
    lost_page: int

    def validate(self) -> None:
        """Check that unchanged leads contributed evidence of retention."""
        if (
            self.stay + self.lost > self.n
            or self.gone > self.n
            or self.same > self.stay
        ):
            raise ValueError("Invalid historical counts")
        if bool(self.kept_page) != bool(self.stay) or bool(self.lost_page) != bool(
            self.lost
        ):
            raise ValueError("Missing or extraneous witness")

    def veto(self) -> bool:
        """Require actual instances of contraction and no example of retention."""
        return self.lost > 0 and not self.stay


class Evidence(NamedTuple):
    """All answers to one training query."""

    near: Interval
    far: Interval
    earlier: int
    disappeared: int

    def withdrawals(self, *, common: bool) -> tuple[bool, ...]:
        """Keep co-occurrence controls on the original opportunities."""
        n = self.near
        return (
            n.veto(),
            n.lost >= 2 and not n.stay,
            n.lost > n.stay,
            n.lost > 0,
            self.far.veto(),
            self.far.veto() and n.veto(),
            n.lost > 0 and n.stay == n.same,
            n.expanded > 0 and not n.stay,
            self.earlier > 0 and self.disappeared == self.earlier,
            n.n > 0 and n.gone == n.n,
            n.stay == 0,
            not common or n.veto(),
        )


ABSENT = Interval(0, 0, 0, 0, 0, 0, 0, 0)
UNKNOWN = Evidence(ABSENT, ABSENT, 0, 0)


def item(line: str, gap: int) -> Evidence:
    """Require the recorded visible gap and the two separate origin widths."""
    at, *values = map(int, line.split())
    if at != gap or len(values) != 18 or min(values) < 0 or values[16] < values[17]:
        raise ValueError("Wrong evidence record")
    near = Interval(*values[:8])
    far = Interval(*values[8:16])
    near.validate()
    far.validate()
    return Evidence(near, far, values[16], values[17])


def histories(primary: Action, rows: Iterator[str]) -> Iterator[Evidence]:
    """Longer spans have no support in the stated lookup."""
    for gap, words in primary:
        yield item(next(rows), gap) if len(words) <= WIDTH else UNKNOWN


def decide(
    actions: dict[str, Action], events: Iterator[Evidence]
) -> tuple[list[int], ...]:
    """Allow historical evidence only to remove previously proposed spans."""
    held: tuple[list[int], ...] = tuple([] for _ in METHODS)
    common = set(actions["all_agree"])
    for edit, evidence in zip(actions["primary"], events, strict=True):
        discard = evidence.withdrawals(common=edit in common)
        for result, skip in zip(held, discard, strict=True):
            if skip:
                result.append(edit[0])
    return held


def read(line: str) -> dict[str, set[int]]:
    """Recover just the proposed locations which were withdrawn."""
    return {key: set(row) for key, row in zip(METHODS, json.loads(line), strict=True)}


def run(evidence: Path) -> None:
    """Read the original forecasts from standard input and nothing from the targets."""
    with evidence.open(encoding="ascii") as file:
        for line in sys.stdin:
            actions = write.read(line).choices()
            changes = decide(actions, histories(actions["primary"], file))
            print(json.dumps(changes, separators=(",", ":")))
        if next(file, None):
            raise ValueError("Excess training records")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    run(parser.parse_args().evidence)
