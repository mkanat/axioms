"""Locate literal displayed text without changing how a paragraph is tokenized."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, NamedTuple, TypedDict
from urllib.parse import unquote

from ai.training.corpus.encyclopedia import QUOTES, tokenize
from ai.training.corpus.pg19 import TOKEN

if TYPE_CHECKING:
    from collections import Counter
    from collections.abc import Iterator

PREFIX = "https://en.wikipedia.org/wiki/"
BAD_ESCAPE = re.compile(r"%(?![0-9a-fA-F]{2})")
CONTROL = re.compile(r"[\x00-\x1f\x7f]")


class Link(TypedDict, total=False):
    """A URL can have no display text, as with many citations."""

    text: str
    url: str


class Node(TypedDict, total=False):
    """Only the publisher's prose fields are relevant."""

    type: str
    value: str
    links: list[Link]
    has_parts: list[Node]


class Span(NamedTuple):
    """A complete, non-overlapping origin in a single paragraph."""

    start: int
    stop: int
    left: int
    right: int
    ordinal: int
    title: str


def paragraphs(
    parts: list[Node], stats: Counter[str], path: tuple[int, ...] = ()
) -> Iterator[tuple[tuple[int, ...], Node]]:
    """Traverse nested sections, keeping the actual indices among all children."""
    for i, node in enumerate(parts):
        kind = node.get("type", "")
        stats["node_" + kind] += 1
        if kind == "section":
            yield from paragraphs(node.get("has_parts", []), stats, (*path, i))
        elif kind == "paragraph":
            yield (*path, i), node


def destination(url: str, stats: Counter[str]) -> str | None:
    """Keep English article paths, rejecting API queries and edit links."""
    if not url.startswith(PREFIX):
        stats["outside"] += 1
        return None
    slug, fragment, _ = url[len(PREFIX) :].partition("#")
    if "?" in slug:
        stats["query"] += 1
        return None
    try:
        title = unquote(slug, errors="strict").replace("_", " ")
    except UnicodeDecodeError:
        title = ""
    if not title.strip() or CONTROL.search(title) or BAD_ESCAPE.search(slug):
        stats["malformed"] += 1
        return None
    if fragment:
        stats["with_fragment"] += 1
    return title


def boundaries(text: str) -> tuple[str, dict[int, int], dict[int, int]]:
    """Get the shared tokenizer's boundaries in original Unicode code points."""
    words: list[str] = []
    starts: dict[int, int] = {}
    stops: dict[int, int] = {}
    for match in TOKEN.finditer(text.translate(QUOTES)):
        starts[match.start()] = len(words)
        words.append(match.group())
        stops[match.end()] = len(words)
    return " ".join(words), starts, stops


def repeated(
    text: str, label: str, pos: int, starts: dict[int, int], stops: dict[int, int]
) -> str:
    """Count which ambiguous displays would become unique under token boundaries."""
    count = 0
    while pos >= 0:
        if pos in starts and pos + len(label) in stops:
            count += 1
            if count > 1:
                return "repeated_many"
        pos = text.find(label, pos + 1)
    return "repeated_one" if count else "repeated_none"


def locate(text: str, links: list[Link], stats: Counter[str]) -> tuple[str, list[Span]]:
    """Require literal uniqueness before checking complete token boundaries."""
    if not links:
        return tokenize(text), []
    line, starts, stops = boundaries(text)
    candidates: list[Span] = []
    stats["links"] += len(links)
    for ordinal, link in enumerate(links):
        label = link.get("text", "")
        if not label:
            stats["no_display"] += 1
            continue
        title = destination(link.get("url", ""), stats)
        if title is None:
            continue
        left = text.find(label)
        if left < 0:
            stats["absent"] += 1
            continue
        if text.find(label, left + 1) >= 0:
            stats[repeated(text, label, left, starts, stops)] += 1
            continue
        right = left + len(label)
        if left not in starts or right not in stops:
            stats["partial"] += 1
            continue
        candidates.append(Span(starts[left], stops[right], left, right, ordinal, title))

    # Discard both sides of any collision, including nested spans and ties.
    matches: list[Span] = []
    candidates.sort()
    end = 0
    for i, span in enumerate(candidates):
        if span.start < end or (
            i + 1 < len(candidates) and candidates[i + 1].start < span.stop
        ):
            stats["overlap"] += 1
        else:
            if matches and span.ordinal < matches[-1].ordinal:
                stats["out_of_order"] += 1
            matches.append(span)
        end = max(end, span.stop)
    stats["located"] += len(matches)
    return line, matches
