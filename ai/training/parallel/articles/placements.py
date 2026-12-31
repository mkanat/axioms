"""Collect and check distinct article witnesses of a transfer at a second site."""

from __future__ import annotations

import argparse
import heapq
import json
import subprocess
from collections import Counter, defaultdict
from itertools import groupby
from operator import itemgetter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.prepare import DEST
from ai.training.parallel.articles.gaps import WIDTH, probes
from ai.training.parallel.articles.origins import END, OUT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

CAP = 5000
type Line = tuple[int, str]


def compile_reader() -> Path:
    """Compile the signed reader against the same index as the literal probes."""
    exe = OUT / "unknown"
    OUT.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "g++",
            "-O3",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            Path(__file__).with_name("unknown.cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    return exe


def search(
    folder: Path, indices: Sequence[Path], pages: Path, *, cap: int = CAP
) -> None:
    """Record every qualifying occurrence in every shard."""
    subprocess.run(
        [compile_reader(), folder, pages, str(cap), str(WIDTH), *indices], check=True
    )


def lines(path: Path) -> Iterator[Line]:
    """Confirm each shard is in query order before merging."""
    last = -1
    with path.open(encoding="utf-8") as f:
        for row in f:
            value, other = row.rstrip("\n").split("\t", 1)
            i = int(value)
            if i < last:
                raise ValueError("Unsorted evidence")
            last = i
            yield i, other


class Place(NamedTuple):
    """A witnessed spelling and the two extra boundary observations."""

    page: int
    row: int
    start: int
    near: int
    far: int
    term: str

    @classmethod
    def parse(cls, line: str) -> Place:
        """Read zero-based article, paragraph, token, two extra signs and words."""
        info, term = line.split("\t")
        page, row, start, near, far = map(int, info.split())
        return cls(page, row, start, near, far, term)

    def check(self, key: str, data: Articles) -> None:
        """Re-read an actual witness with all claimed and omitted positions."""
        omit, direction, opposite, fixed, outside = key.split("\t")
        page = data.at(self.page)
        if not page.first <= self.row < page.stop:
            raise ValueError("Unexpected training page")
        words = data.paragraphs(page)[self.row - page.first].casefold().split()
        if any(words[i : i + 3] == omit.split() for i in range(len(words) - 2)):
            raise ValueError("Forbidden suffix in training paragraph")
        terms = self.term.split()
        if words[self.start : self.start + len(terms)] != terms:
            raise ValueError("Wrong proposed spelling")
        left = [END, *words[: self.start]]
        right = [*words[self.start + len(terms) :], END]
        core = fixed.split()
        edge = outside.split()
        if direction == "-1":
            left, right = right[::-1], left[::-1]
            core.reverse()
            edge.reverse()
        if left[-len(core) :] != core or right[:1] != edge[:1]:
            raise ValueError("Missing position in witness")
        near = left[-len(core) - 1 : -len(core)] == [opposite]
        far = len(edge) == 2 and right[:2] == edge
        if self.near != int(near) or self.far != int(far):
            raise ValueError("Incorrect extra positions")


type Summary = tuple[int, ...]
type Table = dict[str, dict[str, Summary] | None]


def supports() -> tuple[set[int], set[int], set[int], set[int]]:
    """Count distinct training pages at each amount of boundary agreement."""
    return set(), set(), set(), set()


def summarize(evidence: Iterable[Line]) -> dict[str, Summary] | None:
    """Censor the full question if any shard exceeds the origin limit."""
    confirmed = defaultdict(supports)
    first = {}
    for _, line in evidence:
        if line == "*":
            return None
        record = Place.parse(line)
        if not all(w.isalpha() for w in record.term.split()):
            continue
        flags = (1, record.near, record.far, record.near and record.far)
        for i, active in enumerate(flags):
            if active:
                confirmed[record.term][i].add(record.page)
                place = (record.page, record.row, record.start)
                key = (record.term, i)
                first[key] = min(place, first.get(key, place))
    return {
        term: (
            *map(len, r),
            *(x for i in range(4) for x in first.get((term, i), (-1, -1, -1))),
        )
        for term, r in confirmed.items()
    }


def collect(folder: Path, n: int) -> None:
    """Process one question at a time even for millions of observations."""
    source = heapq.merge(
        *(lines(folder / f"s{i}") for i in range(n)), key=itemgetter(0)
    )
    stats = Counter()
    with (folder / "table").open("w", encoding="utf-8") as output:
        for i, group in groupby(source, key=itemgetter(0)):
            readings = summarize(group)
            if readings is None:
                stats["censored"] += 1
                output.write(f"{i}\t*\n")
            else:
                stats["terms"] += len(readings)
                compressed = json.dumps(
                    readings, ensure_ascii=False, separators=(",", ":")
                )
                output.write(f"{i}\t{compressed}\n")
    print(folder, stats, flush=True)


def read(folder: Path) -> Table:
    """Distinguish censored questions from those with no supporting observations."""
    ordered = (folder / "keys").read_text(encoding="utf-8").splitlines()
    table: Table = {k: {} for k in ordered}
    for i, value in lines(folder / "table"):
        table[ordered[i]] = None if value == "*" else json.loads(value)
    return table


def audit(folder: Path, n: int) -> None:
    """Verify every 701st non-censor record against the original training text."""
    source = Articles("train")
    ordered = (folder / "keys").read_text(encoding="utf-8").splitlines()
    verified = 0
    count = 0
    for j in range(n):
        for i, line in lines(folder / f"s{j}"):
            if line != "*":
                if count % 701 == 0:
                    Place.parse(line).check(ordered[i], source)
                    verified += 1
                count += 1
    print(folder, "verified", verified, "of", count, "training records", flush=True)


def prepare(split: str) -> None:
    """Obtain probes and readings before looking at any continuation answers."""
    folder = OUT / f"{split}.gaps"
    folder.mkdir(parents=True, exist_ok=True)
    ordered = sorted(set(probes(split)))
    with (folder / "keys").open("w", encoding="utf-8") as f:
        for key in ordered:
            f.write(key + "\n")
    paths = [x.directory for x in shards()]
    print(folder, len(ordered), "directed questions", flush=True)
    search(folder, paths, DEST / "locations" / "train" / "rows")
    collect(folder, len(paths))
    audit(folder, len(paths))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    prepare(cli.parse_args().split)
