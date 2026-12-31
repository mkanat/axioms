"""Reveal two possible Masses in a second, separate trial after open writing."""

from __future__ import annotations

from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.prompts.audit import bundle
from ai.training.prose.prompts.prepare import choices
from ai.training.prose.prompts.source import key
from ai.training.prose.prompts.stream import WORK, digest

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.prompts.stream import Strings

TASKS = WORK / "recognition"
BLIND = TASKS / "problems.tsv"
KEY = TASKS / "target.digest"


class Problem(NamedTuple):
    """The order of the two answers is independent of the authored pairing."""

    left: Strings
    right: Strings
    a: str
    b: str

    def code(self) -> str:
        """Use the same identifier for either order of the prompts and candidates."""
        return key("recognition", *sorted((" ".join(self.left), " ".join(self.right))))[
            :24
        ]

    def fields(self) -> Strings:
        """Transmit no author, task category, expected answer or other text."""
        return self.code(), " ".join(self.left), " ".join(self.right), self.a, self.b

    def changed(self) -> tuple[int, ...]:
        """Positive d means that the answer is this far after the given position."""
        return tuple(
            d
            for d, (x, y) in enumerate(
                zip(self.left[::-1], self.right[::-1], strict=True), 1
            )
            if x != y
        )

    def validate(self) -> None:
        """Keep the open task distinct from recovering names shown in the prompt."""
        if (
            not self.changed()
            or min(self.changed()) < 4
            or self.a == self.b
            or {self.a, self.b}.intersection(self.left + self.right)
        ):
            raise ValueError(self.code())


class Gold(NamedTuple):
    """Sign gives the author's assignment after the blind reorderings."""

    track: str
    family: str
    problem: Problem
    sign: int


def original() -> Iterator[Gold]:
    """Build both orders using only the printed texts."""
    for track in ("pairs", "more"):
        for name, sides in groupby(choices(track), lambda q: q.family):
            x, y = sides
            a, b = sorted((x.text.prompt, y.text.prompt), key=lambda s: key("left", s))
            u, v = sorted(
                (x.goal()[0], y.goal()[0]),
                key=lambda c, p=a, q=b: key("candidate", p, q, c),
            )
            item = Problem(tuple(a.split()), tuple(b.split()), u, v)
            item.validate()
            same = (a == x.text.prompt) == (u == x.goal()[0])
            yield Gold(track, name, item, 1 if same else -1)


def anonymous() -> str:
    """Mask each assignment before counting."""
    rows = sorted("\t".join(entry.problem.fields()) + "\n" for entry in original())
    return "".join(rows)


def target_hash() -> str:
    """Register the exact author preferences in one opaque digest."""
    return (
        key(*sorted((g.track, g.family, g.problem.code(), g.sign) for g in original()))
        + "\n"
    )


def prepare() -> None:
    """Require a valid completed open ledger, including both sides of every pair."""
    answers = bundle().book("pairs", "more")
    if len(answers) != 720 or answers.keys() != {
        q.text.code() for k in ("pairs", "more") for q in choices(k)
    }:
        raise ValueError("Open recognition cases incomplete")
    TASKS.mkdir(parents=True, exist_ok=True)
    BLIND.write_text(anonymous(), encoding="utf-8")
    KEY.write_text(target_hash(), encoding="utf-8")
    print(digest(BLIND), "blind problems")


def problems(path: Path = BLIND) -> Iterator[Problem]:
    """Use only the blind file at observation time."""
    seen = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        code, x, y, a, b = line.split("\t")
        item = Problem(tuple(x.split()), tuple(y.split()), a, b)
        item.validate()
        if code != item.code() or code in seen:
            raise ValueError("Duplicate or mismatched problem")
        seen.add(code)
        yield item


if __name__ == "__main__":
    prepare()
