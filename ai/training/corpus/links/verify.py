"""Audit row ordering and every retained span against its exact source revision."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
from heapq import merge
from importlib import import_module
from multiprocessing import get_context
from typing import TYPE_CHECKING, NamedTuple
from urllib.parse import unquote, urlsplit

from ai.training.corpus import abstracts
from ai.training.corpus.encyclopedia import QUOTES
from ai.training.corpus.links.fetch import DEST, RAW, shards
from ai.training.corpus.links.lookup import Paragraphs, References
from ai.training.corpus.links.plan import PLANS, SPLITS, config, verify_ids
from ai.training.corpus.pg19 import TOKEN
from ai.training.corpus.structured import SHARDS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from re import Match

    from ai.training.corpus.links.lookup import Page
    from ai.training.corpus.links.parse import Node


def intervals(part: str) -> list[range]:
    """Check the complete page and paragraph ID sequences before using offsets."""
    counts = [0] * SHARDS
    pos = 0
    last = (-1, -1)
    with (
        (DEST / f"{part}.pages").open("rb") as pages,
        (DEST / f"{part}.ids").open("rb") as ids,
        (PLANS / f"{part}.ids").open("rb") as expected,
    ):
        for key, line in zip(expected, pages, strict=True):
            fields = line.split(b"\t", 6)
            i, at, start, stop = map(int, fields[2:6])
            chunk = key * (stop - start)
            if (
                key != fields[0] + b"\n"
                or (i, at) <= last
                or start != pos
                or stop < start
                or ids.read(len(chunk)) != chunk
            ):
                raise ValueError(f"Page or row mismatch in {part} at {pos}")
            last = i, at
            pos = stop
            counts[i] += 1
        if ids.read(1):
            raise ValueError("Trailing paragraph IDs")
    with Paragraphs(part) as text:
        if len(text) != pos or text.page_count != sum(counts):
            raise ValueError("Unexpected row count")
    result: list[range] = []
    page_nr = 0
    for count in counts:
        result.append(range(page_nr, page_nr + count))
        page_nr += count
    return result


def prose(sections: list[Node]) -> Iterator[tuple[tuple[int, ...], Node]]:
    """Read sections depth first, independently of the extraction routine."""
    stack: list[tuple[tuple[int, ...], Node]] = [
        ((i,), node) for i, node in reversed(list(enumerate(sections)))
    ]
    while stack:
        path, item = stack.pop()
        if item.get("type") == "section":
            children = item.get("has_parts", [])
            for i in reversed(range(len(children))):
                stack.append(((*path, i), children[i]))
        elif item.get("type") == "paragraph":
            yield path, item


def check_paragraph(
    raw: Node, row: int, refs: References, tokens: list[Match[str]]
) -> int:
    """Verify every displayed anchor, its raw and token intervals, and its URL."""
    text = raw.get("value", "")
    links = refs.links(row)
    end = 0
    for link in links:
        a, b = link.char_start, link.char_stop
        if link.link_ordinal < 0:
            raise ValueError(f"Negative source ordinal at row {row}")
        source = raw.get("links", [])[link.link_ordinal]
        label = source.get("text", "")
        url = urlsplit(source.get("url", ""))
        title = unquote(url.path.removeprefix("/wiki/"), errors="strict").replace(
            "_", " "
        )
        target = refs.target(link.target)
        if (
            link.row != row
            or not end <= link.start < link.stop <= len(tokens)
            or tokens[link.start].start() != a
            or tokens[link.stop - 1].end() != b
        ):
            raise ValueError(
                f"Inconsistent token interval in {refs.split} at row {row}"
            )
        if text[a:b] != label or text.find(label) != a or text.rfind(label) != a:
            raise ValueError(
                f"Inconsistent literal display in {refs.split} at row {row}"
            )
        if (
            (url.scheme, url.netloc) != ("https", "en.wikipedia.org")
            or url.query
            or not url.path.startswith("/wiki/")
            or target.key != link.target
            or target.title != title
        ):
            raise ValueError(f"Inconsistent anchor in {refs.split} at row {row}")
        end = link.stop
    return len(links)


class Source(NamedTuple):
    """Keep split-local lookups out of the incoming source fields."""

    at: int
    page: Page
    text: Paragraphs
    refs: References

    def audit(self, content: str | None) -> int:
        """Require matching source locations, paragraph texts and editorial spans."""
        row = self.page.first
        sections: list[Node] = json.loads(content) if content else []
        links = 0
        for path, node in prose(sections):
            tokens = list(TOKEN.finditer(node.get("value", "").translate(QUOTES)))
            line = " ".join(match.group() for match in tokens)
            if not line:
                continue
            if (
                self.text.text(row) != line
                or self.text.path(row) != path
                or self.text.by_row(row) != self.page
            ):
                raise ValueError(f"Text mismatch in {self.text.split} at row {row}")
            links += check_paragraph(node, row, self.refs, tokens)
            row += 1
        if row != self.page.stop:
            raise ValueError(f"Unexplained paragraph count in {self.page.page}")
        return links


def ordered(numbers: range, text: Paragraphs, refs: References) -> Iterator[Source]:
    """Map page indices back to Parquet locations."""
    for i in numbers:
        page = text.page(i)
        yield Source(page.source_row, page, text, refs)


class Job(NamedTuple):
    """One source file and the split-local page ranges it should contain."""

    shard: int
    name: str
    ranges: dict[str, range]


def audit(job: Job) -> Counter[str]:
    """Map the bounded working set for one shard and release it before the next."""
    counts: Counter[str] = Counter()
    with ExitStack() as stack:
        readers = [
            ordered(
                numbers,
                stack.enter_context(Paragraphs(part)),
                stack.enter_context(References(part)),
            )
            for part, numbers in job.ranges.items()
        ]
        entries = merge(*readers)
        item = next(entries, None)
        options = config() | {"temp_directory": str(DEST / "audit" / str(job.shard))}
        db = stack.enter_context(import_module("duckdb").connect(config=options))
        db.execute(
            """SELECT file_row_number, identifier, version.identifier, name, url, sections
               FROM read_parquet(?, file_row_number=true)""",
            [str(RAW / job.name)],
        )
        while item and (block := db.fetchmany(32)):
            for n, identifier, revision, title, url, sections in block:
                if item is None:
                    break
                if n < item.at:
                    continue
                p = item.page
                if (n, identifier, revision, title, url) != (
                    item.at,
                    p.page,
                    p.revision,
                    p.title,
                    p.url,
                ):
                    raise ValueError(f"Mismatch in {job.name} row {n}")
                counts[item.text.split] += item.audit(sections)
                item = next(entries, None)
        if item is not None:
            raise ValueError(f"Unvisited page in {job.name}")
    print(job.shard, dict(counts), flush=True)
    return counts


def main() -> None:
    """Verify the published text and labels. No examples are printed."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parts", nargs="+", choices=SPLITS, default=SPLITS)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    verify_ids(PLANS, abstracts.DEST)
    schedule = {part: intervals(part) for part in args.parts}
    jobs = [
        Job(i, file.name, {part: ranges[i] for part, ranges in schedule.items()})
        for i, file in enumerate(shards())
    ]
    totals: Counter[str] = Counter()
    with ProcessPoolExecutor(
        max_workers=args.workers, mp_context=get_context("spawn")
    ) as pool:
        for result in pool.map(audit, jobs):
            totals.update(result)
    for part in args.parts:
        stats = json.loads((DEST / f"{part}.json").read_text(encoding="utf-8"))
        if totals[part] != stats["single"] + stats["multiple"]:
            raise ValueError("Unverified labels")
    print("Verified", dict(totals))


if __name__ == "__main__":
    main()
