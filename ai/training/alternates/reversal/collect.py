"""Read only marked rows in additional articles and exclude repeated passages."""

from __future__ import annotations

import argparse
import mmap
import os
import subprocess
import tempfile
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.alternates.common import ARTICLES, LINKS, compile_scan
from ai.training.alternates.reversal.choices import answers
from ai.training.alternates.reversal.overlap import key
from ai.training.alternates.reversal.prepare import ROOT
from ai.training.alternates.terms import registry
from ai.training.corpus.links.merge import ROW

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.alternates.reversal.choices import Answer
    from ai.training.alternates.terms import Term


def select(articles: Path, links: Path, folder: Path) -> None:
    """Use the opening-mark positions solely to seek the next paragraphs."""
    subprocess.run(
        [
            compile_scan("reversal/select", folder),
            articles,
            links,
            folder / "rows",
            "(",
        ],
        check=True,
    )


def marked(links: Path, folder: Path) -> Iterator[tuple[int, int, int, bytes]]:
    """Seek the original case-preserving paragraphs, with bounded read-ahead."""
    with (
        (folder / "rows").open(encoding="ascii") as locations,
        (links / "train.txt").open("rb") as text,
        (links / "train.rows").open("rb") as file,
        mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ) as index,
    ):
        os.posix_fadvise(text.fileno(), 0, 0, os.POSIX_FADV_RANDOM)
        for line in locations:
            row, page, n = map(int, line.split())
            start = ROW.unpack_from(index, row * ROW.size)[0]
            stop = ROW.unpack_from(index, (row + 1) * ROW.size)[0]
            raw = os.pread(text.fileno(), stop - start, start)
            if not raw.endswith(b"\n"):
                raise ValueError("Incomplete paragraph")
            yield row, page, n, raw


class Use(NamedTuple):
    """Position of the visible mark, selected spelling, prior use and hidden tokens."""

    position: int
    x: int
    prior: int
    text: str


class Openings:
    """Pick only the longest training expression to the left of each mark."""

    def __init__(self, forms: list[Term], offers: dict[int, Answer]) -> None:
        """No information after the mark affects eligibility."""
        self.lookup = {tuple(t.text.split()): i for i, t in enumerate(forms)}
        self.names = {
            x: (" " + forms[a.y].text.casefold() + " ") for x, a in offers.items()
        }

    def read(self, words: list[str]) -> Iterator[Use]:
        """Capture up to four hidden positions including a possible closing mark."""
        for i, mark in enumerate(words):
            if mark != "(":
                continue
            x = -1
            prior = 0
            for j in range(max(0, i - 3), i):
                x = self.lookup.get(tuple(words[j:i]), -1)
                if x >= 0:
                    if x in self.names:
                        prior = int(
                            self.names[x]
                            in (" " + " ".join(words[:j]).casefold() + " ")
                        )
                    break
            yield Use(i, x, prior, " ".join(words[i + 1 : i + 5]))


def remove_prior(seen: set[bytes], path: Path) -> None:
    """Check all eligible paragraph digests against the previous records."""
    record = Struct("16s")
    with path.open("rb") as f:
        while batch := f.read(record.size * 65536):
            seen.difference_update(x for (x,) in record.iter_unpack(batch))


def collect(links: Path, folder: Path, reader: Openings) -> None:
    """Keep each complete paragraph once, including all its visible openings."""
    seen: set[bytes] = set()
    duplicates = 0
    with tempfile.TemporaryFile("w+t", encoding="utf-8", dir=folder) as temp:
        for row, page, n, raw in marked(links, folder):
            digest = key(raw)
            if digest in seen:
                duplicates += 1
                continue
            seen.add(digest)
            events = list(reader.read(raw.decode().split()))
            if len(events) != n:
                raise ValueError("Opening count differs from original paragraph")
            for item in events:
                print(digest.hex(), row, page, *item, file=temp)
        before = len(seen)
        remove_prior(seen, folder / "prior")
        print(
            duplicates,
            "later copies",
            before - len(seen),
            "prior matches",
            len(seen),
            "fresh paragraphs",
        )
        temp.seek(0)
        retained = eligible = selected = 0
        with (folder / "uses").open("w", encoding="utf-8") as out:
            for line in temp:
                token, rest = line.split(" ", 1)
                if bytes.fromhex(token) not in seen:
                    continue
                retained += 1
                x = int(rest.split(" ", 4)[3])
                eligible += x >= 0
                if x in reader.names:
                    selected += 1
                    out.write(rest)
        print(
            retained,
            "fresh openings",
            eligible,
            "eligible spellings",
            selected,
            "with proposals",
        )


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    select(ARTICLES, LINKS, ROOT)
    collect(LINKS, ROOT, Openings(registry(), answers()))
