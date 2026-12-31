"""Measure repeated complete text separately from alignment and writing."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus import encyclopedia
from ai.training.corpus.simple.pair import (
    COHORTS,
    EVALUATION,
    TRAINING,
    Pair,
    folder,
)
from ai.training.corpus.simple.source import DEST

if TYPE_CHECKING:
    from collections.abc import Iterator


class Sample(NamedTuple):
    """One pair's case-folded openings and complete sequence of Simple rows."""

    en: str
    simple: str
    body: list[str]


def samples(base: Path, part: str) -> Iterator[Sample]:
    """Read exactly the page intervals, with no markers added to the text."""
    with (
        (base / f"{part}.en.txt").open(encoding="utf-8") as en,
        (base / f"{part}.simple.txt").open(encoding="utf-8") as simple,
        (base / f"{part}.spans").open(encoding="ascii") as spans,
        (base / f"{part}.simple.all").open(encoding="utf-8") as body,
    ):
        row = 0
        for a, b, line in zip(en, simple, spans, strict=True):
            left, right = map(int, line.split())
            if row != left or left > right:
                raise ValueError("Discontinuous page range")
            row = right
            pages = [
                s.removesuffix("\n").casefold() for s in islice(body, right - left)
            ]
            first = b.removesuffix("\n").casefold()
            if len(pages) != right - left or (pages[0] if pages else "") != first:
                raise ValueError("Misplaced first paragraph")
            yield Sample(a.removesuffix("\n").casefold(), first, pages)
        if body.read(1):
            raise ValueError("Unassigned paragraphs")


def longest(x: str, y: str) -> int:
    """Check all maximal continuous agreements, handling repeated tokens."""
    words = x.split()
    locations: dict[str, list[int]] = {}
    for i, w in enumerate(words):
        locations.setdefault(w, []).append(i)
    before: dict[int, int] = {}
    best = 0
    for w in y.split():
        after: dict[int, int] = {}
        for i in locations.get(w, ()):
            n = before.get(i - 1, 0) + 1
            after[i] = n
            best = max(best, n)
        before = after
    return best


class Record(NamedTuple):
    """First prior witnesses, counts of reused rows and direct source agreement."""

    en: str
    simple: str
    en_any: str
    simple_any: str
    whole: str
    repeated: int
    exact: int
    run: int
    keep: int


def digest(raw: str) -> bytes:
    """Use a full digest to keep the page and paragraph tables in memory."""
    return hashlib.sha256(raw.encode()).digest()


class Prior:
    """Retain the first earlier page only. Admit either opening as a witness."""

    def __init__(self) -> None:
        """Start with no evidence."""
        self.openings: dict[bytes, str] = {}
        self.rows: dict[bytes, str] = {}
        self.articles: dict[bytes, str] = {}

    def add(self, pair: Sample, location: str) -> Record:
        """Compare before inserting either member of the new pair."""
        a, b = digest(pair.en), digest(pair.simple)
        body = [digest(p) for p in pair.body if p]
        page = digest("\n".join(pair.body))
        keep = bool(
            pair.en and pair.simple and a not in self.rows and b not in self.rows
        )
        out = Record(
            self.openings.get(a, "-"),
            self.openings.get(b, "-"),
            self.rows.get(a, "-"),
            self.rows.get(b, "-"),
            self.articles.get(page, "-"),
            sum(k in self.rows for k in body),
            int(pair.en == pair.simple),
            longest(pair.en, pair.simple),
            int(keep),
        )
        for key, text in ((a, pair.en), (b, pair.simple)):
            if text:
                self.openings.setdefault(key, location)
                self.rows.setdefault(key, location)
        if body:
            self.articles.setdefault(page, location)
            for key in body:
                self.rows.setdefault(key, location)
        return out


def scan(base: Path, parts: tuple[str, ...]) -> None:
    """Keep screened row ordinals separate from the full text streams."""
    prior = Prior()
    for part in parts:
        for cohort in COHORTS:
            measure(prior, folder(base, cohort), part, cohort)


def measure(prior: Prior, directory: Path, part: str, cohort: str) -> None:
    """Write one repeat ledger without conditioning the original opportunities."""
    totals: Counter[str] = Counter()
    with TemporaryDirectory(dir=directory) as tmp:
        records = Path(tmp) / f"{part}.overlap"
        clean = Path(tmp) / f"{part}.clean"
        with (
            records.open("w", encoding="ascii") as ledger,
            clean.open("w", encoding="ascii") as chosen,
        ):
            for i, pair in enumerate(samples(directory, part)):
                row = prior.add(pair, f"{cohort}/{part}/{i}")
                ledger.write("\t".join(map(str, row)) + "\n")
                if row.keep:
                    chosen.write(f"{i}\n")
                totals["pairs"] += 1
                totals["clean"] += row.keep
                totals["exact"] += row.exact
                totals["prior_en"] += row.en != "-"
                totals["prior_simple"] += row.simple != "-"
                totals["any_en"] += row.en_any != "-"
                totals["any_simple"] += row.simple_any != "-"
                totals["whole"] += row.whole != "-"
                totals["repeated"] += row.repeated
                totals["six"] += row.run >= 6
                totals["twelve"] += row.run >= 12
                totals["thirty_two"] += row.run >= 32
        for path in (records, clean):
            result = directory / path.name
            if result.exists() and result.read_bytes() != path.read_bytes():
                raise ValueError(f"Changed overlap for {result}")
            if not result.exists():
                path.replace(result)
    print(cohort, part, json.dumps(totals, sort_keys=True), flush=True)


def legacy(base: Path, parts: tuple[str, ...], original: Path) -> None:
    """Locate Simple openings in the entire ordinary 2023 training-lead file."""
    targets: dict[bytes, int] = {}
    for part in parts:
        for cohort in COHORTS:
            with (folder(base, cohort) / f"{part}.simple.txt").open("rb") as lines:
                for line in lines:
                    if line != b"\n":
                        targets[digest(line.decode().casefold())] = 0
    with (
        (original / "train.txt").open("rb") as source,
        (original / "train.ids").open("rb") as ids,
    ):
        for line, page in zip(source, ids, strict=True):
            key = digest(line.decode().casefold())
            if key in targets:
                if targets[key]:
                    raise ValueError("Duplicate lead in ordinary corpus")
                targets[key] = int(page)
    for part in parts:
        for cohort in COHORTS:
            publish(folder(base, cohort), part, targets)


def publish(directory: Path, part: str, targets: dict[bytes, int]) -> None:
    """Name the first English witness regardless of whether it is the source."""
    counts: Counter[str] = Counter()
    with TemporaryDirectory(dir=directory) as tmp:
        out = Path(tmp) / f"{part}.legacy"
        with (
            out.open("w", encoding="ascii") as output,
            (directory / f"{part}.meta").open(encoding="utf-8") as pages,
            (directory / f"{part}.simple.txt").open("rb") as simple,
        ):
            for line, s in zip(pages, simple, strict=True):
                match = targets.get(digest(s.decode().casefold()), 0)
                output.write(f"{match}\n")
                if match:
                    counts["own" if match == Pair.read(line).en else "other"] += 1
        out.replace(directory / out.name)
    print(directory, part, dict(counts), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("development", "evaluation"))
    parser.add_argument("--legacy", action="store_true")
    args = parser.parse_args()
    splits = TRAINING if args.phase == "development" else (*TRAINING, *EVALUATION)
    if args.legacy:
        legacy(
            DEST,
            TRAINING if args.phase == "development" else EVALUATION,
            encyclopedia.DEST,
        )
    else:
        scan(DEST, splits)
