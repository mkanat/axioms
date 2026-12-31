"""Propose exchanges of letter Collections from their observed positions."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.movement_letters.motions import (
    MAX_HEAD,
    MAX_OPENING,
    MIN_ROW,
    MIN_TAIL,
    Inventory,
    Rotation,
    unique,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

OPPOSITE = {".": "?", "?": "."}
type Cuts = tuple[Rotation, ...]


def rotations(text: str) -> Iterator[Rotation]:
    """Enumerate all opening exchanges without seeing a second string."""
    body, end = text[:-1], text[-1]
    if end not in OPPOSITE or not (
        body.isascii() and body.isalpha() and body.islower()
    ):
        raise ValueError("Use lowercase ASCII letters followed by . or ?")
    if len(body) < MIN_ROW:
        return
    first, second = (MAX_OPENING, MAX_HEAD) if end == "." else (MAX_HEAD, MAX_OPENING)
    stop = len(body) - MIN_TAIL
    for i in range(1, min(first + 1, stop)):
        for j in range(i + 1, min(i + second, stop) + 1):
            if body[:j] != body[i:j] + body[:i]:
                a, h = (body[:i], body[i:j]) if end == "." else (body[i:j], body[:i])
                yield Rotation(a, h, body[j:])


def render(cut: Rotation, end: str) -> str:
    """Read the same Collections in the order associated with one terminal."""
    return cut.first(end) + cut.tail + end


class Evidence(NamedTuple):
    """Observed movements and the two inventories induced by shared positions."""

    counts: Counter[tuple[str, str]]
    roles: Inventory
    pooled: frozenset[str]

    @classmethod
    def learn(cls, rows: Iterable[Rotation]) -> Evidence:
        """Recompute the inventories from the available observations only."""
        counts = Counter((a, h) for a, h, _ in rows)
        roles = Inventory.shared(counts)
        return cls(counts, roles, roles.openings | roles.heads)

    def accepts(self, cut: Rotation) -> bool:
        """Require the observed direction of both pieces relative to the mark."""
        return cut.opening in self.roles.openings and cut.head in self.roles.heads

    def select(self, cuts: Cuts) -> dict[str, Cuts]:
        """Filter competing explanations of a known pair of strings."""
        lengths = [len(c.tail) for c in cuts]
        short = min(lengths, default=0)
        long = max(lengths, default=0)
        return {
            "all": cuts,
            "shortest": tuple(c for c in cuts if len(c.tail) == short),
            "longest": tuple(c for c in cuts if len(c.tail) == long),
            "seen": tuple(c for c in cuts if (c.opening, c.head) in self.counts),
            "opening": tuple(c for c in cuts if c.opening in self.roles.openings),
            "mover": tuple(c for c in cuts if c.head in self.roles.heads),
            "pooled": tuple(
                c for c in cuts if c.opening in self.pooled and c.head in self.pooled
            ),
            "roles": tuple(filter(self.accepts, cuts)),
        }

    def choose(self, cuts: Iterable[Rotation], target: str) -> str:
        """Prefer the longest exchanged prefix, then the most observations."""
        return min(
            (
                (len(c.tail), -self.counts[(c.opening, c.head)], render(c, target))
                for c in cuts
            ),
            default=(0, 0, ""),
        )[2]

    def write(self, source: str) -> dict[str, str]:
        """Try learned pairs, shared positions and the reciprocal check."""
        cuts = tuple(rotations(source))
        options = self.select(cuts)
        target = OPPOSITE[source[-1]]
        replies = {
            k: self.choose(options[k], target) for k in ("seen", "pooled", "roles")
        }
        replies["screened"] = self.choose(filter(self.accepts, options["seen"]), target)
        reply = replies["roles"]
        if (
            reply
            and self.choose(filter(self.accepts, rotations(reply)), source[-1])
            == source
        ):
            replies["cycle"] = reply
        else:
            replies["cycle"] = ""
        return replies

    def infer(self, source: str) -> dict[str, str]:
        """Let any first piece move with a known second, starting nearest the origin."""
        end = source[-1]
        right, wrong = self.roles.heads, self.roles.openings
        if end == "?":
            right, wrong = wrong, right
        candidates = tuple(rotations(source))
        replies = {}
        for name, vocabulary in (
            ("second", right),
            ("opposite", wrong),
            ("either", self.pooled),
        ):
            options = []
            for cut in candidates:
                first, second = (
                    (cut.opening, cut.head) if end == "." else (cut.head, cut.opening)
                )
                if second in vocabulary:
                    options.append(
                        (len(first), -len(second), render(cut, OPPOSITE[end]))
                    )
            replies[name] = min(options, default=(0, 0, ""))[2]
        return replies


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+")
    evidence = Evidence.learn(unique())
    for prompt in parser.parse_args().inputs:
        print(prompt)
        for name, result in (evidence.write(prompt) | evidence.infer(prompt)).items():
            print(name, result or "-")
