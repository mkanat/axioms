"""Check the same Meaning questions at increasing scales of PG-19 prose."""

from __future__ import annotations

import argparse
from array import array
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT, number
from ai.training.meaning.run import probes
from ai.training.scale_meaning.run import opposition, report

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.scale_meaning.run import Window

RECORD = Struct("=III")
CHECKPOINTS = (1_000_000, 10_000_000, 100_000_000)


def paragraphs(path: Path, *, deduplicate: bool, slots: int = 1 << 26) -> Iterator[str]:
    """Replace exact repeats by empty rows to preserve book boundaries."""
    if not deduplicate:
        with path.open(encoding="utf-8") as rows:
            for row in rows:
                yield row.casefold()
        return

    # The prepared training set has 37.3 million paragraphs. Two fixed arrays
    # take 1 GiB together. Hashes only locate candidates. Check the actual text.
    digests = array("q", [0]) * slots
    offsets = array("Q", [0]) * slots
    offset = dropped = kept = 0
    with path.open("rb") as source, path.open("rb") as prior:
        for raw in source:
            folded = raw.decode().casefold()
            digest = hash(folded)
            slot = digest % slots
            while offsets[slot]:
                if digests[slot] == digest:
                    prior.seek(offsets[slot] - 1)
                    if prior.readline().decode().casefold() == folded:
                        dropped += 1
                        yield ""
                        break
                slot = (slot + 1) % slots
            else:
                kept += 1
                if kept >= slots:
                    raise ValueError("Increase paragraph lookup capacity")
                digests[slot] = digest
                offsets[slot] = offset + 1
                yield folded
            offset += len(raw)
    print("Repeated paragraphs removed", dropped)


class Index:
    """Keep neighboring Mass IDs in separate files, one per requested row."""

    def __init__(self, directory: Path, wanted: set[str]):
        """Code zero indicates a missing neighbor at a paragraph edge."""
        self.paths = {w: directory / str(i) for i, w in enumerate(sorted(wanted))}
        self.pending = {w: bytearray() for w in wanted}
        self.codes = {"": 0}
        self.books: list[int] = []
        self.tokens = 0

    def flush(self, word: str) -> None:
        """Bound memory even if one symbol occurs millions of times."""
        with self.paths[word].open("ab") as f:
            f.write(self.pending[word])
        self.pending[word].clear()

    def add(self, book: int, tokens: list[str]) -> None:
        """Save all selected occurrences in order with exact left and right IDs."""
        self.tokens += len(tokens)
        for i, word in enumerate(tokens):
            buffer = self.pending.get(word)
            if buffer is None:
                continue
            left = tokens[i - 1] if i else ""
            right = tokens[i + 1] if i + 1 < len(tokens) else ""
            a = self.codes.setdefault(left, len(self.codes))
            b = self.codes.setdefault(right, len(self.codes))
            buffer.extend(RECORD.pack(book, a, b))
            if len(buffer) >= 131072:
                self.flush(word)

    def read(self, word: str, origins: list[str]) -> list[Window]:
        """Supply the same two adjacent origins as the WikiText calculation."""
        return [
            (self.books[i], "", origins[a], origins[b], "")
            for i, a, b in RECORD.iter_unpack(self.paths[word].read_bytes())
        ]

    def scan(
        self, source: Path, targets: tuple[int, ...], *, deduplicate: bool = False
    ) -> Iterator[int]:
        """Pause after each complete book that crosses a target, then at EOF."""
        next_goal = iter(targets)
        goal = next(next_goal, None)
        previous = ""
        book = 0
        rows = paragraphs(source / "train.txt", deduplicate=deduplicate)
        with (source / "train.ids").open(encoding="utf-8") as ids:
            for doc, row in zip(ids, rows, strict=True):
                if doc != previous:
                    if goal is not None and self.tokens >= goal:
                        for word in self.pending:
                            self.flush(word)
                        yield self.tokens
                        goal = next(next_goal, None)
                    book = len(self.books)
                    self.books.append(number(doc.strip()))
                    previous = doc
                self.add(book, row.split())
        for word in self.pending:
            self.flush(word)
        yield self.tokens


def main() -> None:
    """Stream once, scoring the original questions and both replications."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--equal",
        action="store_true",
        help="Compare equal numbers of uses per quartet.",
    )
    parser.add_argument(
        "--deduplicate",
        action="store_true",
        help="Keep only each paragraph's first use.",
    )
    args = parser.parse_args()
    source = ROOT / "pg19"
    if not (source / "ready").exists():
        raise FileNotFoundError(
            "Prepare PG-19 first as described in ai/training/corpus"
        )
    primary = probes() + opposition()
    additional = probes("replication.txt")
    wanted = {w for _, words in primary + additional for w in words}
    base = ROOT / "scale_meaning"
    base.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=base) as directory:
        index = Index(Path(directory), wanted)
        targets = () if args.deduplicate else CHECKPOINTS
        for tokens in index.scan(source, targets, deduplicate=args.deduplicate):
            print(
                tokens,
                "tokens",
                len(index.books),
                "books",
                len(index.codes) - 1,
                "distinct neighboring Masses",
                flush=True,
            )
            origins = list(index.codes)

            def read(word: str, labels: list[str] = origins) -> list[Window]:
                return index.read(word, labels)

            report(primary, read, None, adjacent_only=True, equal=args.equal)
            print("Balanced replication")
            report(additional, read, None, adjacent_only=True, equal=args.equal)


if __name__ == "__main__":
    main()
