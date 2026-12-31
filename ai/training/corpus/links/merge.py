"""Publish continuous paragraph rows and sparse, evaluation-only link records."""

from __future__ import annotations

import argparse
import json
import shutil
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.links.fetch import DEST
from ai.training.corpus.links.plan import PARTS, PLANS
from ai.training.corpus.structured import SHARDS

if TYPE_CHECKING:
    from typing import BinaryIO

# All three index streams end with a sentinel for the exclusive stop offset.
ROW = Struct("<QQI")  # text offset, source path offset, page ordinal
OFFSET = Struct("<Q")
ORDER = ("dev", "train", "test")


class Targets:
    """Give each title a stable key. Resolve only exact, unique current titles."""

    def __init__(self, stack: ExitStack, stage: Path, titles: Path) -> None:
        """Positive entries are source IDs, zero marks multiple IDs per title."""
        self.lookup: dict[bytes, int] = {}
        with titles.open("rb") as rows:
            for row in rows:
                page, title = row.rstrip(b"\n").split(b"\t")
                self.lookup[title] = 0 if title in self.lookup else int(page)
        self.names = stack.enter_context((stage / "targets.tsv").open("wb"))
        self.index = stack.enter_context((stage / "targets.idx").open("wb"))
        self.next_id = 1
        self.position = 0

    def key(self, title: bytes) -> int:
        """Allow colons in confirmed article titles. Reject unconfirmed namespaces."""
        entry = self.lookup.get(title)
        if entry is not None and entry < 0:
            return -entry
        if not entry and b":" in title:
            return 0
        page = str(entry) if entry else "-"
        status = "unresolved" if entry is None else ("exact" if entry else "ambiguous")
        key = self.next_id
        self.next_id += 1
        # Negative entries cache assigned opaque keys. No key reaches the text.
        self.lookup[title] = -key
        record = f"{key}\t{page}\t{status}\t".encode() + title + b"\n"
        self.index.write(OFFSET.pack(self.position))
        self.names.write(record)
        self.position += len(record)
        return key

    def save_development(self, stage: Path) -> None:
        """Allow scoring development without opening titles first used later."""
        self.names.flush()
        self.index.flush()
        shutil.copyfile(stage / "targets.tsv", stage / "dev.targets.tsv")
        shutil.copyfile(stage / "targets.idx", stage / "dev.targets.idx")
        with (stage / "dev.targets.idx").open("ab") as index:
            index.write(OFFSET.pack(self.position))


def totals(folder: Path) -> Counter[str]:
    """Account for every incoming link, including empty display and overlaps."""
    stats: Counter[str] = Counter()
    for i in range(SHARDS):
        stats.update(json.loads((folder / f"{i}.json").read_text(encoding="utf-8")))
    buckets = (
        "no_display",
        "outside",
        "query",
        "malformed",
        "absent",
        "repeated_none",
        "repeated_one",
        "repeated_many",
        "partial",
        "overlap",
        "located",
    )
    if stats["links"] != sum(stats[b] for b in buckets):
        raise ValueError("Incomplete display or location accounting")
    if stats["node_paragraph"] != stats["empty"] + stats["rows"]:
        raise ValueError("Incomplete paragraph accounting")
    return stats


class Output:
    """Join physical source parts in order, indexing by row and page independently."""

    def __init__(
        self, stack: ExitStack, stage: Path, split: str, targets: Targets
    ) -> None:
        """Keep annotations and even their byte offsets out of the prose index."""

        def stream(ext: str) -> BinaryIO:
            return stack.enter_context((stage / f"{split}.{ext}").open("wb"))

        self.targets = targets
        self.folder = PARTS / split
        self.stats = totals(self.folder)
        self.pages = stream("pages")
        self.page_idx = stream("pages.idx")
        self.ids = stream("ids")
        self.rows = stream("rows")
        self.paths = stream("paths")
        self.text = stream("txt")
        self.links = stream("links.tsv")
        self.link_idx = stream("links.idx")
        self.page_nr = self.row = 0
        self.page_bytes = self.path_bytes = self.text_bytes = self.link_bytes = 0

    def label(self, line: bytes) -> None:
        """Write the final reference label after exact title resolution."""
        title, start, stop, tail = line.split(b"\t", 3)
        target = self.targets.key(title)
        if not target:
            self.stats["unconfirmed_colon"] += 1
            return
        self.stats["single" if int(stop) - int(start) == 1 else "multiple"] += 1
        record = b"\t".join(
            (str(self.row).encode(), start, stop, str(target).encode(), tail)
        )
        self.links.write(record)
        self.link_bytes += len(record)

    def page(self, line: bytes, rows: BinaryIO, labels: BinaryIO) -> None:
        """Leave a page with no prose as a zero-width interval in source order."""
        page, rev, shard, source, count, tail = line.split(b"\t", 5)
        size = int(count)
        start = str(self.row).encode()
        stop = str(self.row + size).encode()
        record = b"\t".join((page, rev, shard, source, start, stop, tail))
        self.page_idx.write(OFFSET.pack(self.page_bytes))
        self.pages.write(record)
        self.page_bytes += len(record)
        self.ids.write((page + b"\n") * size)
        for _ in range(size):
            path, n, text = rows.readline().split(b"\t", 2)
            self.rows.write(ROW.pack(self.text_bytes, self.path_bytes, self.page_nr))
            self.text.write(text)
            self.text_bytes += len(text)
            self.paths.write(path + b"\n")
            self.path_bytes += len(path) + 1
            self.link_idx.write(OFFSET.pack(self.link_bytes))
            for _ in range(int(n)):
                self.label(labels.readline())
            self.row += 1
        self.page_nr += 1

    def write(self) -> None:
        """Require exhaustive consumption of all three input streams."""
        for i in range(SHARDS):
            with (
                (self.folder / f"{i}.pages").open("rb") as pages,
                (self.folder / f"{i}.rows").open("rb") as rows,
                (self.folder / f"{i}.labels").open("rb") as labels,
            ):
                for line in pages:
                    self.page(line, rows, labels)
                if rows.read(1) or labels.read(1):
                    raise ValueError(f"Unused input rows in {self.folder}/{i}")
            if i % 10 == 9:
                print(
                    self.folder.name,
                    i + 1,
                    "shards",
                    self.row,
                    "paragraphs",
                    flush=True,
                )
        self.link_idx.write(OFFSET.pack(self.link_bytes))
        self.page_idx.write(OFFSET.pack(self.page_bytes))
        self.rows.write(ROW.pack(self.text_bytes, self.path_bytes, self.page_nr))
        if self.page_nr != self.stats["pages"] or self.row != self.stats["rows"]:
            raise ValueError("Unexpected final page or paragraph count")
        if (
            self.stats["located"]
            != self.stats["single"]
            + self.stats["multiple"]
            + self.stats["unconfirmed_colon"]
        ):
            raise ValueError("Incomplete final label accounting")


def merge(parts: tuple[str, ...]) -> None:
    """Assign keys in deterministic first-occurrence order and publish closed files."""
    with TemporaryDirectory(dir=DEST) as tmp:
        stage = Path(tmp)
        with ExitStack() as target_files:
            targets = Targets(target_files, stage, PLANS / "titles.tsv")
            for part in parts:
                with ExitStack() as files:
                    output = Output(files, stage, part, targets)
                    output.write()
                    if part == "dev":
                        targets.save_development(stage)
                    (stage / f"{part}.json").write_text(
                        json.dumps(output.stats, sort_keys=True) + "\n",
                        encoding="utf-8",
                    )
                    print(part, dict(output.stats), flush=True)
            targets.index.write(OFFSET.pack(targets.position))
        for file in stage.iterdir():
            file.replace(DEST / file.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dev-only",
        action="store_true",
        help="Publish development first in a fresh directory",
    )
    args = parser.parse_args()
    if args.dev_only and (DEST / "train.txt").exists():
        parser.error(
            "Publishing development alone would truncate the full target directory"
        )
    merge(("dev",) if args.dev_only else ORDER)
