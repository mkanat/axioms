"""Keep ordered article prose separate from all editorial labels."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
from importlib import import_module
from multiprocessing import get_context
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.links.fetch import DEST, RAW, shards
from ai.training.corpus.links.parse import locate, paragraphs
from ai.training.corpus.links.plan import PARTS, PLANS, SPLITS, config

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.corpus.links.parse import Node


class Page(NamedTuple):
    """A selected physical page revision and its source attribution."""

    n: int
    part: str
    page: int
    revision: int
    title: str
    url: str


class Task(NamedTuple):
    """One verified shard, with its selection in matching physical order."""

    i: int
    name: str
    parts: tuple[str, ...]

    def selected(self) -> Iterator[Page]:
        """Exclude other splits before parsing section content."""
        with (PLANS / f"{self.i}.tsv").open(encoding="utf-8") as rows:
            for line in rows:
                n, part, page, rev, title, url = line.rstrip("\n").split("\t")
                if part in self.parts:
                    yield Page(int(n), part, int(page), int(rev), title, url)

    def articles(self) -> Iterator[tuple[Page, str | None]]:
        """Join the planned revision to the full source without reordering text."""
        selected = self.selected()
        pending = next(selected, None)
        options = config() | {"temp_directory": str(DEST / "duck" / str(self.i))}
        with import_module("duckdb").connect(config=options) as db:
            db.execute(
                """
                SELECT file_row_number, identifier, version.identifier, sections
                FROM read_parquet(?, file_row_number=true)
                """,
                [str(RAW / self.name)],
            )
            while pending and (block := db.fetchmany(32)):
                for n, page, revision, sections in block:
                    if pending is None:
                        break
                    if n < pending.n:
                        continue
                    if (n, page, revision) != (
                        pending.n,
                        pending.page,
                        pending.revision,
                    ):
                        raise ValueError(f"Unexpected revision in {self.name} row {n}")
                    yield pending, sections
                    pending = next(selected, None)
            if pending is not None:
                raise ValueError(f"Unfinished page selection in {self.name}")


class Writer:
    """Spool the source path, original case and label coordinates separately."""

    def __init__(self, stack: ExitStack, i: int, part: str) -> None:
        """Keep one set of streams per split, even when there are zero pages."""
        self.stats: Counter[str] = Counter()
        self.i = i
        folder = PARTS / part
        folder.mkdir(exist_ok=True, parents=True)
        self.base = folder / str(i)
        self.pages: TextIO = stack.enter_context(
            self.base.with_suffix(".pages").open("w", encoding="utf-8")
        )
        self.text: TextIO = stack.enter_context(
            self.base.with_suffix(".rows").open("w", encoding="utf-8")
        )
        self.labels: TextIO = stack.enter_context(
            self.base.with_suffix(".labels").open("w", encoding="utf-8")
        )

    def add(self, page: Page, sections: str | None) -> None:
        """Write all nonempty paragraphs, including those without a link."""
        self.stats["pages"] += 1
        count = 0
        nodes: list[Node] = json.loads(sections) if sections else []
        for path, node in paragraphs(nodes, self.stats):
            text, spans = locate(
                node.get("value", ""), node.get("links", []), self.stats
            )
            if not text:
                self.stats["empty"] += 1
                continue
            self.stats["tokens"] += text.count(" ") + 1
            self.stats["rows"] += 1
            count += 1
            where = ".".join(map(str, path))
            self.text.write(f"{where}\t{len(spans)}\t{text}\n")
            for s in spans:
                self.labels.write(
                    f"{s.title}\t{s.start}\t{s.stop}\t{s.left}\t{s.right}\t{s.ordinal}\n"
                )
        if not count:
            self.stats["no_prose"] += 1
        self.pages.write(
            f"{page.page}\t{page.revision}\t{self.i}\t{page.n}\t{count}\t{page.title}\t{page.url}\n"
        )


def extract(task: Task) -> None:
    """One worker owns all streams for one input file."""
    with ExitStack() as stack:
        outputs = {part: Writer(stack, task.i, part) for part in task.parts}
        for page, sections in task.articles():
            outputs[page.part].add(page, sections)
    for part, writer in outputs.items():
        writer.base.with_suffix(".json").write_text(
            json.dumps(writer.stats, sort_keys=True) + "\n", encoding="utf-8"
        )
        print(
            task.i,
            part,
            writer.stats["pages"],
            "pages",
            writer.stats["rows"],
            "rows",
            writer.stats["located"],
            "spans",
            flush=True,
        )


def main() -> None:
    """Read all planned shards, optionally doing one split first."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--parts", nargs="+", choices=SPLITS, default=SPLITS)
    parser.add_argument("--shards", nargs="+", type=int)
    args = parser.parse_args()
    if not (PLANS / "counts.json").exists():
        raise ValueError("Run plan before extraction")
    tasks = [
        Task(i, file.name, tuple(args.parts))
        for i, file in enumerate(shards())
        if args.shards is None or i in args.shards
    ]
    with ProcessPoolExecutor(
        max_workers=args.workers, mp_context=get_context("spawn")
    ) as pool:
        list(pool.map(extract, tasks))


if __name__ == "__main__":
    main()
