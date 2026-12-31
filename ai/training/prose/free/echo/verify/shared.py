"""Compare one-step choices on identical prefixes before any trajectories diverge."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.prose.free.echo.verify.policy import WRITERS, Observed, choose

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.free.echo.verify.offers import Words
    from ai.training.prose.free.echo.verify.policy import Ballot

FIELDS = (
    "steps",
    "same_text",
    "all_repeat",
    "allow",
    "exhausted",
    "changed",
    "repeat",
    "vs_signed",
    "signed_only",
    "other_only",
    "both_repeat",
    "both_avoid",
)


def compare(
    b: Ballot, origins: frozenset[int], training: dict[Words, Observed]
) -> dict[str, Counter[str]]:
    """Keep all visible positions and alternative offers fixed, including the original."""
    empty = {m.interval: Observed(0, 0, 0, 0) for tests in b.repetitions for m in tests}
    choices = {tag: choose(tag, b, origins, training) for tag in WRITERS}
    choices["signed_training"] = choose(
        "signed", b._replace(supplied=empty), origins, training
    )
    choices["signed_supplied"] = choose("signed", b, origins, empty)
    single = len({o.reply for o in b.choices}) == 1
    signed = choices["signed"].winner
    repeats = bool(b.repetitions[signed])
    out = {}
    for tag, pick in choices.items():
        other = pick.winner
        different = b.choices[other].reply != b.choices[signed].reply
        again = bool(b.repetitions[other])
        out[tag] = Counter(
            {
                "steps": 1,
                "same_text": int(single),
                "all_repeat": int(all(b.repetitions)),
                "allow": int(not pick.cause),
                "exhausted": pick.exhausted,
                "changed": int(b.choices[other].reply != b.choices[0].reply),
                "repeat": int(again),
                "vs_signed": int(different),
                "signed_only": int(different and repeats and not again),
                "other_only": int(different and again and not repeats),
                "both_repeat": int(different and repeats and again),
                "both_avoid": int(different and not repeats and not again),
            }
        )
    return out


class Shared:
    """Keep the first repeat per Combined draft separate from the later overlaps."""

    def __init__(self) -> None:
        """Retain the first step, plus the denominator of all such steps."""
        self.counts: dict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)
        self.first: set[tuple[str, int]] = set()

    def observe(self, panel: str, n: int, evidence: dict[str, Counter[str]]) -> None:
        """Visit the original decisions in recorded order."""
        scopes = ["all"]
        if (panel, n) not in self.first:
            self.first.add((panel, n))
            scopes.append("first")
        for scope in scopes:
            for tag, data in evidence.items():
                self.counts[(panel, scope, tag)].update(data)

    def write(self, output: Path) -> None:
        """Verify the four types of disagreement and publish all totals."""
        with output.open("w", encoding="ascii", newline="") as source:
            writer = csv.writer(source, delimiter="\t", lineterminator="\n")
            writer.writerow(("sample", "scope", "tag", *FIELDS))
            for key, data in sorted(self.counts.items()):
                if sum(data[k] for k in FIELDS[-4:]) != data["vs_signed"] or set(
                    FIELDS
                ) != set(data):
                    raise ValueError("Bad attribution")
                writer.writerow((*key, *(data[k] for k in FIELDS)))
