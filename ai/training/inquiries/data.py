"""Visible positions in a question, a passage, and optionally an example answer."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator


ROOT = Path("tmp/symbols/inquiries")
SPLITS = ("dev", "reserve", "final")
TOKEN = re.compile(r"\w+|[^\w\s]")
type Words = tuple[str, ...]


class Prompt(NamedTuple):
    """The complete information available to an ordinary writer."""

    passage: Words
    question: Words


class Example(NamedTuple):
    """A demonstration gives the words in the reply as another row."""

    prompt: Prompt
    answer: Words


def tokenize(text: str) -> Words:
    """Keep every maximal run of word characters, then each punctuation mark."""
    return tuple(TOKEN.findall(text))


def fold(words: Words) -> Words:
    """Ignore case within each position."""
    return tuple(x.casefold() for x in words)


def training() -> Iterator[Example]:
    """Supply the visible example rows, without indicating where answers came from."""
    with (ROOT / "train" / "examples.jsonl").open(encoding="utf-8") as f:
        for line in f:
            p, q, a = json.loads(line)
            yield Example(Prompt(tuple(p), tuple(q)), tuple(a))


def request_path(split: str) -> Path:
    """Return the name of a file containing only a passage and a question per line."""
    if split not in SPLITS:
        raise ValueError(split)
    return ROOT / split / "requests.jsonl"


def requests(split: str) -> Iterator[Prompt]:
    """Give a fresh prompt for every question in the declared order."""
    with request_path(split).open(encoding="utf-8") as f:
        for line in f:
            p, q = json.loads(line)
            yield Prompt(tuple(p), tuple(q))
