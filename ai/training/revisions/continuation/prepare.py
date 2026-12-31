"""Give both versions the same IDs without collapsing unseen words into End."""

from __future__ import annotations

import argparse
import hashlib
import sys
from array import array
from contextlib import ExitStack
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

SOURCE = Path("tmp/symbols/revisions")
ROOT = SOURCE / "continuation"
HERE = Path(__file__).resolve().parent
BATCH = 1 << 20


class Counts(NamedTuple):
    """Observed page and token counts after tokenization, including punctuation."""

    pages: int
    old: int
    current: int
    retained: int
    added: int


def lexicon(target: Path) -> dict[str, int]:
    """Keep vocabulary order for independent writing and scoring."""
    with target.open(encoding="utf-8") as stream:
        result = {s[:-1]: i for i, s in enumerate(stream)}
    if result.get("") != 0:
        raise ValueError("Missing End")
    return result


def lines(input_file: Path, *, pilot: str = "") -> Iterator[str]:
    """When rehearsing, reserve a tenth of development leads as queries."""
    with input_file.open(encoding="utf-8") as stream:
        for s in stream:
            if not pilot or (int(s.partition("\t")[0]) % 10 == 0) == (pilot == "dev"):
                yield s


class Spans:
    """Write a stream of paragraphs using the shared prose Text format."""

    def __init__(self, stack: ExitStack, dest: Path) -> None:
        """End each paragraph with a zero and keep two leading zeros."""
        dest.mkdir(parents=True, exist_ok=True)
        self.file = stack.enter_context((dest / "text").open("wb"))
        self.words: array[int] = array("I", [0, 0])
        self.starts: array[int] = array("I")
        self.offset = 0
        self.dest = dest

    def flush(self) -> None:
        """Avoid holding the whole training corpus in memory."""
        self.words.tofile(self.file)
        self.offset += len(self.words)
        self.words = array("I")

    def add(self, text: str, ids: dict[str, int]) -> None:
        """Case-fold as in the other prose experiments."""
        self.starts.append(self.offset + len(self.words))
        tokens = text.casefold().split()
        if not tokens:
            raise ValueError("Expected two nonempty paragraphs")
        for word in tokens:
            self.words.append(ids.setdefault(word, len(ids)))
        self.words.append(0)
        if len(self.words) >= BATCH:
            self.flush()

    def finish(self) -> int:
        """Write the final sentinel and return the count of ordinary words."""
        self.flush()
        self.starts.append(self.offset)
        with (self.dest / "starts").open("wb") as stream:
            self.starts.tofile(stream)
        return self.offset - len(self.starts) - 1


def encode(root: Path, split: str, rows: Iterable[str]) -> Counts:
    """Read both first paragraphs, independent of their similarity or length."""
    if sys.byteorder != "little" or array("I").itemsize != 4:
        raise ValueError("Use little-endian four-byte unsigned integers")
    path = root / split
    path.mkdir(parents=True, exist_ok=True)
    ids = {"": 0} if split == "train" else lexicon(root / "train" / "words")
    known = 0 if split == "train" else len(ids)
    same = n = 0
    digest = hashlib.sha256()
    with ExitStack() as stack:
        old = Spans(stack, path / "old")
        new = Spans(stack, path / "current")
        labels = stack.enter_context((path / "labels").open("w", encoding="ascii"))
        for n, s in enumerate(rows, 1):
            if not s.endswith("\n"):
                raise ValueError("Incomplete line")
            digest.update(s.encode())
            page, rev, a, b, past, now = s[:-1].split("\t")
            print(int(page), int(rev), int(a), int(b), file=labels, sep="\t")
            old.add(past, ids)
            new.add(now, ids)
            same += past.casefold() == now.casefold()
            if n % 500000 == 0:
                print(split, n, "pages", len(ids), "Masses", flush=True)
        result = Counts(n, old.finish(), new.finish(), same, len(ids) - max(known, 1))
    if n == 0 or len(ids) >= 2**31:
        raise ValueError("Invalid corpus or vocabulary size")
    with (path / "words").open("w", encoding="utf-8") as stream:
        for word, i in ids.items():
            if i >= known:
                print(word, file=stream)
    (path / "input").write_text(f"{digest.hexdigest()}\n{result}\n", encoding="utf-8")
    return result


def prepare(part: str) -> None:
    """Use disjoint page partitions for final training, development and test."""
    if part == "pilot":
        for side in ("train", "dev"):
            subset = lines(SOURCE / "dev.leads.tsv", pilot=side)
            print(part, side, encode(ROOT / "pilot", side, subset))
    else:
        print(part, encode(ROOT, part, lines(SOURCE / f"{part}.leads.tsv")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("pilot", "train", "dev", "test"))
    prepare(parser.parse_args().part)
