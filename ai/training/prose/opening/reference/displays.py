"""Replay original revision text for a sealed list of successful placements."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from functools import cache
from importlib import import_module
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.links.fetch import RAW
from ai.training.corpus.links.lookup import Paragraphs, References
from ai.training.corpus.links.parse import boundaries, destination, locate
from ai.training.corpus.links.plan import PLANS, config
from ai.training.prose.opening.reference.events import WORK, Event

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.corpus.links.lookup import Link, Page
    from ai.training.corpus.links.parse import Node

type Index = dict[int, list[Event]]


def events(split: str, ps: Paragraphs) -> dict[int, Index]:
    """Take only the physical positions selected by the placement and label audit."""
    by_shard: dict[int, Index] = {}
    with (WORK / f"{split}.events").open(encoding="ascii") as rows:
        for line in rows:
            event = Event._make(map(int, line.split()[:3]))
            page = ps.by_row(event.row)
            by_shard.setdefault(page.shard, {}).setdefault(page.source_row, []).append(
                event
            )
    return by_shard


def source(shard: int, selected: Index) -> Iterator[tuple[int, int, int, list[Node]]]:
    """Ask the corpus reader for just the selected revisions of this split."""
    options = config() | {"temp_directory": str(WORK / "duck")}
    with import_module("duckdb").connect(config=options) as db:
        db.execute(
            """
            SELECT file_row_number, identifier, version.identifier, sections
            FROM read_parquet(?, file_row_number=true)
            WHERE file_row_number IN (SELECT unnest(?))
            """,
            [str(RAW / f"enwiki_namespace_0_{shard}.parquet"), sorted(selected)],
        )
        while block := db.fetchmany(8):
            for n, page, revision, sections in block:
                yield n, page, revision, json.loads(sections)


def paragraph(nodes: list[Node], path: tuple[int, ...]) -> Node:
    """Use the original path through sections including all nonparagraph siblings."""
    for i in path[:-1]:
        nodes = nodes[i].get("has_parts", [])
    node = nodes[path[-1]]
    if node.get("type") != "paragraph":
        raise ValueError("Source path is not a paragraph")
    return node


def unique_colons(rows: Iterable[bytes]) -> set[bytes]:
    """Keep a colon title only when it occurs once in the article directory."""
    seen: Counter[bytes] = Counter()
    for row in rows:
        if b":" in row:
            title = row.rstrip(b"\n").split(b"\t", 1)[1]
            seen[title] += 1
    return {title for title, n in seen.items() if n == 1}


@cache
def confirmed() -> set[bytes]:
    """Use the same corpus-wide article-title directory as the publisher."""
    with (PLANS / "titles.tsv").open("rb") as rows:
        return unique_colons(rows)


def article(title: str) -> bool:
    """Apply the publication stage's exclusion of unconfirmed namespaces."""
    return ":" not in title or title.encode("utf-8") in confirmed()


def check(node: Node, original: str, spans: list[Link]) -> None:
    """Confirm literal text, display ordinals and all located positions."""
    line, extracted = locate(node.get("value", ""), node.get("links", []), Counter())
    if line != original or [t[1:3] + t[4:7] for t in spans] != [
        s[:5] for s in extracted if article(s.title)
    ]:
        raise ValueError("Replay disagrees with the published preparation")


class Duplicate(NamedTuple):
    """A repeated candidate display with at least one fitting full-token span."""

    start: int
    stop: int


def repeated(text: str, display: str) -> bool:
    """Require uniqueness even if the other occurrence overlaps."""
    pos = text.find(display)
    return pos >= 0 and text.find(display, pos + 1) >= 0


def ambiguous(
    node: Node, starts: dict[int, int], stops: dict[int, int]
) -> Iterator[Duplicate]:
    """Keep only discarded English-article displays amenable to this placement."""
    text = node.get("value", "")
    for link in node.get("links", []):
        label = link.get("text", "")
        title = destination(link.get("url", ""), Counter())
        if not label or not title or not article(title) or not repeated(text, label):
            continue
        i = text.find(label)
        while i >= 0:
            end = i + len(label)
            if i in starts and end in stops:
                yield Duplicate(starts[i], stops[end])
            i = text.find(label, i + 1)


def possible(spans: list[Duplicate], start: int, width: int) -> str:
    """Separate direct candidates from strictly enclosing candidates."""
    relevant = {s for s in spans if s.start <= start and s.stop >= start + width}
    direct = Duplicate(start, start + width) in relevant
    if direct:
        return "both" if len(relevant) > 1 else "exact"
    return "inside" if relevant else "none"


class Replay(NamedTuple):
    """Each answer can be checked without assigning an ambiguous label."""

    same_raw: bool
    source_repeated: bool
    copy_repeated: bool
    source_candidate: str
    copy_candidate: str

    def labels(self) -> Iterator[tuple[str, str]]:
        """Summarize availability and the reasons for display ineligibility."""
        yield "raw", "same" if self.same_raw else "different"
        yield "source_direct", "repeated" if self.source_repeated else "unique"
        yield "copy_direct", "repeated" if self.copy_repeated else "unique"
        yield (
            "possible_direct",
            (
                "neither"
                if self.copy_repeated and self.source_repeated
                else "one"
                if self.copy_repeated or self.source_repeated
                else "both"
            ),
        )
        yield "source_candidate", self.source_candidate
        yield "copy_candidate", self.copy_candidate
        a = self.source_candidate != "none"
        b = self.copy_candidate != "none"
        yield "candidate_any", "both" if a and b else "one" if a or b else "neither"


def replay(node: Node, e: Event) -> Replay:
    """Assess literal uniqueness in the publisher's original string."""
    text = node.get("value", "")
    _, starts, stops = boundaries(text)
    lo = {i: p for p, i in starts.items()}
    hi = {i: p for p, i in stops.items()}
    x = text[lo[0] : hi[e.width]]
    y = text[lo[e.offset] : hi[e.offset + e.width]]
    spans = list(ambiguous(node, starts, stops))
    return Replay(
        x == y,
        repeated(text, x),
        repeated(text, y),
        possible(spans, 0, e.width),
        possible(spans, e.offset, e.width),
    )


def read(
    shard: int, selected: Index, ps: Paragraphs, refs: References
) -> Iterator[tuple[Event, Page, Replay]]:
    """Filter by revision ID before resolving the path of each selected paragraph."""
    seen: set[int] = set()
    for n, page, rev, sections in source(shard, selected):
        if n in seen:
            raise ValueError(("Repeated source row", shard, n))
        seen.add(n)
        for event in selected[n]:
            meta = ps.by_row(event.row)
            if (meta.shard, meta.source_row, meta.page, meta.revision) != (
                shard,
                n,
                page,
                rev,
            ):
                raise ValueError(("Wrong revision", shard, n))
            node = paragraph(sections, ps.path(event.row))
            check(node, ps.text(event.row), refs.links(event.row))
            yield event, meta, replay(node, event)
    if seen != set(selected):
        raise ValueError(("Missed requested revision", shard))


def summarize(split: str) -> None:
    """Count candidate exclusions on exactly the earlier successful events."""
    counts: Counter[tuple[str, str, str]] = Counter()
    with Paragraphs(split) as ps, References(split) as refs:
        by_shard = events(split, ps)
        with (WORK / f"{split}.exclusions").open("w", encoding="ascii") as out:
            for shard, selected in sorted(by_shard.items()):
                print(
                    "Reading shard", shard, "for", len(selected), "articles", flush=True
                )
                for e, meta, result in read(shard, selected, ps, refs):
                    print(*e, *result, file=out)
                    tags = (
                        "all",
                        "one" if e.width == 1 else "wider",
                        "first" if e.row == meta.first else "later",
                    )
                    for group in tags:
                        counts[(group, "events", "n")] += 1
                        counts.update((group, f, s) for f, s in result.labels())
    with (WORK / f"{split}.displays").open("w", encoding="ascii") as out:
        print("group aspect status events", file=out)
        for key, n in sorted(counts.items()):
            print(*key, n, file=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    summarize(parser.parse_args().split)
