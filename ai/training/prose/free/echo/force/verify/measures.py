"""Reconstruct held-out goals, paragraph classes and paired counts after issue."""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass, field
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from .source import Training, padded, same

if TYPE_CHECKING:
    from pathlib import Path

    from .source import Files, Words


class Reference(NamedTuple):
    """A labelled opening used only after writing."""

    row: int
    page: int
    kind: str
    clean: bool
    alphabetic: bool
    disjoint: bool
    left: Words

    def groups(self) -> set[str]:
        """Form the common paragraph and target subsets."""
        result = {self.kind}
        if self.clean:
            result.add("clear_plain")
            if self.alphabetic:
                result.add("alphabetic_clear")
        if self.disjoint:
            result.add("disjoint_targets")
        return result


class Author:
    """Read the reference without using a trial's answer or reported flags."""

    def __init__(self, files: Files) -> None:
        """Recheck the character classes on known and unfamiliar spellings."""
        self.text = files.read(files.target / "text", stream=True)
        self.starts = files.read(files.target / "starts", stream=True)
        self.pages = files.read(files.target / "pages", stream=True)
        self.one = files.read(files.prose / f"literal/{files.split}.one", stream=True)
        self.matches = files.read(
            files.prose / f"overlap/{files.split}.rows", stream=True
        )
        self.pilot = Training(files) if files.pilot else None
        self.markers: set[int] = set()
        self.letters = bytearray()
        with (
            (files.index / "words").open(encoding="utf-8") as known,
            (files.target / "new").open(encoding="utf-8") as extra,
        ):
            for i, line in enumerate(chain(known, extra)):
                word = line.removesuffix("\n")
                self.letters.append(word.isalpha())
                if word in {"{", "}", "|", "\\"}:
                    self.markers.add(i)
                if i % 1_000_000 == 0:
                    files.checkpoint()
        if self.letters != (files.target / "letters").read_bytes():
            raise ValueError("Alphabetic spelling table differs")
        self.previous: dict[tuple[int, int], tuple[int, int]] = {}
        self.row = -1
        self.kind = ""
        self.clean = False

    def load(self, row: int) -> None:
        """Check training overlap against One widths and pilot training text."""
        start, stop = self.starts[row : row + 2]
        words = tuple(self.text[start : stop - 1])
        begin = start - row - 2
        widths = tuple(self.one[8 * begin : 8 * (begin + len(words)) : 8])
        shared = widths[-1] == len(words), max(widths) >= 32
        same(
            ("exposure", row),
            tuple(map(bool, self.matches[2 * row : 2 * row + 2])),
            shared,
        )
        if self.pilot:
            same(("pilot exposure", row), self.pilot.shared(words), any(shared))
        if not self.markers.isdisjoint(words):
            self.kind = "marker"
        elif 2 * sum(self.letters[w] for w in words) < len(words):
            self.kind = "sparse"
        else:
            self.kind = "plain"
        self.clean = self.kind == "plain" and not any(shared)
        self.row = row

    def reference(self, t: Words) -> Reference:
        """Recover the true suffix from the request number and paragraph starts."""
        n, h, overlap = t[:3]
        row = max(0, self.row)
        while n >= self.starts[row + 1] - row - 3:
            row += 1
        if self.row != row:
            self.load(row)
        before, end = self.previous.get((h, overlap), (-1, 0))
        disjoint = before != row or n >= end
        if disjoint:
            self.previous[(h, overlap)] = row, n + (6 - h)
        pos = n + row + 3
        left = tuple(self.text[pos : min(pos + 3, self.starts[row + 1] - 1)])
        letters = all(self.letters[x] for x in t[7:13])
        return Reference(
            row, self.pages[row], self.kind, self.clean, letters, disjoint, left
        )


class Outcome(NamedTuple):
    """One ordinary or paired comparison at the specified horizon."""

    before: bool
    after: bool
    changed: bool
    supported: bool
    applied: bool
    offered: bool
    real: bool

    @property
    def net(self) -> int:
        """Compute the paired change in correct replies."""
        return int(self.after) - int(self.before)


def outcome(
    r: Reference, width: int, old: Words, offer: Words | None, used: int
) -> Outcome:
    """Keep abstention distinct from immediate End and changes beyond the horizon."""
    goal = padded(r.left, width)
    base = old[:width]
    proposal = offer[:width] if offer is not None else ()
    answer = proposal if used else base
    return Outcome(
        base == goal,
        answer == goal,
        base != answer,
        offer is not None,
        bool(used),
        proposal == goal,
        len(r.left) >= width,
    )


@dataclass(slots=True)
class Counts:
    """Accumulate one article at a time to bound memory on large splits."""

    n: int = 0
    articles: int = 0
    supported: int = 0
    applied: int = 0
    offered_correct: int = 0
    changed: int = 0
    base: int = 0
    trial: int = 0
    gains: int = 0
    losses: int = 0
    real: int = 0
    base_real: int = 0
    trial_real: int = 0
    gains_real: int = 0
    losses_real: int = 0
    up: int = 0
    down: int = 0
    changed_articles: int = 0
    first_gain: int = 0
    first_loss: int = 0
    first_change_gain: int = 0
    first_change_loss: int = 0
    max_loss: int = 0
    top: list[int] = field(default_factory=lambda: [0])
    page: int = -1
    prior: int = 0
    moved: bool = False

    def finish(self) -> None:
        """Score the current article as a unit, including zero changes."""
        net = self.trial - self.base - self.prior
        self.up += net > 0
        self.down += net < 0
        self.max_loss = max(self.max_loss, -net)
        if net > 0:
            self.top = sorted([*self.top, net], reverse=True)[:10]
        self.moved = False
        self.prior = self.trial - self.base

    def add(self, page: int, o: Outcome) -> None:
        """Count complete changes, including both proposals being wrong."""
        gain = o.after and not o.before
        loss = o.before and not o.after
        if self.page != page:
            self.finish()
            self.page = page
            self.articles += 1
            self.first_gain += gain
            self.first_loss += loss
        if o.changed and not self.moved:
            self.moved = True
            self.changed_articles += 1
            self.first_change_gain += gain
            self.first_change_loss += loss
        self.n += 1
        self.supported += o.supported
        self.applied += o.applied
        self.offered_correct += o.offered
        self.changed += o.changed
        self.base += o.before
        self.trial += o.after
        self.gains += gain
        self.losses += loss
        if o.real:
            self.real += 1
            self.base_real += o.before
            self.trial_real += o.after
            self.gains_real += gain
            self.losses_real += loss

    def values(self) -> dict[str, int]:
        """Compute dependent fields from counts accumulated independently."""
        self.finish()
        return {
            "n": self.n,
            "articles": self.articles,
            "supported": self.supported,
            "applied": self.applied,
            "offered_correct": self.offered_correct,
            "kept_end": self.supported - self.applied,
            "changed": self.changed,
            "base": self.base,
            "trial": self.trial,
            "gains": self.gains,
            "losses": self.losses,
            "changed_neither": self.changed - self.gains - self.losses,
            "real": self.real,
            "base_real": self.base_real,
            "trial_real": self.trial_real,
            "gains_real": self.gains_real,
            "losses_real": self.losses_real,
            "up": self.up,
            "down": self.down,
            "changed_articles": self.changed_articles,
            "first_gain": self.first_gain,
            "first_loss": self.first_loss,
            "first_change_gain": self.first_change_gain,
            "first_change_loss": self.first_change_loss,
            "max_gain": self.top[0],
            "top_ten_net": sum(self.top),
            "max_loss": self.max_loss,
            "both": self.trial - self.gains,
        }


type Panels = defaultdict[tuple[str, ...], Counts]


def compare(path: Path, dimensions: int, panels: Panels) -> int:
    """Check every column of the sealed table, including empty scopes."""
    seen: set[tuple[str, ...]] = set()
    with path.open(encoding="ascii") as stream:
        rows = csv.reader(stream, delimiter="\t")
        names = next(rows)[dimensions:]
        expected = (
            [
                "n",
                "articles",
                "base",
                "trial",
                "changed",
                "both",
                "gains",
                "losses",
                "first_gain",
                "first_loss",
                "up",
                "down",
            ]
            if path.name == "contrasts.tsv"
            else [k for k in Counts().values() if k != "both"]
        )
        same(("metric columns", path), names, expected)
        for row in rows:
            key = tuple(row[:dimensions])
            if key in seen:
                raise ValueError(("repeated scope", path, key))
            seen.add(key)
            values = panels[key].values()
            for name, value in zip(names, row[dimensions:], strict=True):
                same((path, key, name), int(value), values[name])
    same(("missing scopes", path), set(panels) - seen, set())
    return len(seen)
