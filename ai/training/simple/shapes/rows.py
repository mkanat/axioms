"""Visible units observed between repetitions of the prevailing last Mass."""

from __future__ import annotations

from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

HERE = Path(__file__).parent
SIMPLE = ROOT / "simple"
WORK = SIMPLE / "shapes"
SIDES = ("en", "simple")
PROMPTS = ("places", "people", "machines", "stories")
SPLITS = ("calibrate", "dev", "reserve", "test")
ARTICLES = (*SPLITS, *(f"different/{x}" for x in SPLITS))
TASKS = ("split", "join", "split-simple", "join-en")
type Words = tuple[str, ...]
type Rows = tuple[Words, ...]


def numbered(path: Path) -> Iterator[tuple[int, Words]]:
    """Read one side only, keeping blank rows and assigning zero-based positions."""
    with path.open(encoding="utf-8", newline="\n") as lines:
        for i, line in enumerate(lines):
            yield i, tuple(line.removesuffix("\n").casefold().split())


def pairs(folder: Path, split: str) -> Iterator[tuple[int, Words, Words]]:
    """Take each paired article in the original order."""
    with ExitStack() as streams:
        left, right = [
            streams.enter_context(
                (folder / f"{split}.{side}.txt").open(encoding="utf-8", newline="\n")
            )
            for side in SIDES
        ]
        for i, (a, b) in enumerate(zip(left, right, strict=True)):
            yield i, tuple(a.casefold().split()), tuple(b.casefold().split())


def boundaries(folder: Path) -> Counter[str]:
    """Count the last Mass in each training introduction."""
    return Counter(x[-1] for _, a, b in pairs(folder, "train") for x in (a, b) if x)


def bodies(words: Words, end: str) -> Rows:
    """Drop an incomplete tail. An adjacent pair of marks leaves an empty unit."""
    start = 0
    out: list[Words] = []
    for i, word in enumerate(words):
        if word == end:
            out.append(words[start:i])
            start = i + 1
    return tuple(out)


def singleton(a: Words) -> bool:
    """Limit the length of the single unit supplied or aligned."""
    return 6 <= len(a) <= 96


def double(a: Words, b: Words) -> bool:
    """Require nontrivial units on either side of the internal mark."""
    return (
        min(len(a), len(b)) >= 3
        and max(len(a), len(b)) <= 96
        and len(a) + len(b) <= 128
    )


def opening(units: Rows, end: str, *, split: bool) -> Words:
    """Return the complete supplied opening excluding its final mark, or no request."""
    if split:
        return units[0] if units and singleton(units[0]) else ()
    if len(units) < 2 or not double(units[0], units[1]):
        return ()
    return (*units[0], end, *units[1])


def side_for(task: str) -> str:
    """Use English single units and Simple pairs by default. Also test the reverse."""
    return {"split": "en", "join": "simple", "split-simple": "simple", "join-en": "en"}[
        task
    ]


class Query(NamedTuple):
    """The second publication or another rendering is never part of a request."""

    key: str
    text: Words


def articles(folder: Path, part: str, task: str, end: str) -> Iterator[Query]:
    """Select by a source-only test. Leave scoring the other rendering for later."""
    split = task.startswith("split")
    for i, row in numbered(folder / f"{part}.{side_for(task)}.txt"):
        text = opening(bodies(row, end), end, split=split)
        if text:
            yield Query(str(i), text)


def projects(folder: Path, *, split: bool) -> Iterator[tuple[str, str]]:
    """Select one side of each prompt once before writing."""
    for label in PROMPTS:
        with (folder / f"{label}.tsv").open(encoding="utf-8") as f:
            for line in f:
                key, one, two = line.removesuffix("\n").split("\t")
                yield f"{label}_{key}", one if split else two


def supplied(
    lines: Iterable[tuple[str, str]], end: str, *, split: bool
) -> Iterator[Query]:
    """Tokenize a newly supplied line by the original Mass convention."""
    for key, text in lines:
        tokens = tuple(tokenize(text).casefold().split())
        parts = bodies(tokens, end)
        if len(parts) != (1 if split else 2) or not tokens or tokens[-1] != end:
            raise ValueError(f"Unexpected number of units at {key}")
        yield Query(key, tokens[:-1])
