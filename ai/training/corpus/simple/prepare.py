"""Pair introductions and preserve complete Simple accounts without writer labels."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from contextlib import ExitStack
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus import encyclopedia
from ai.training.corpus.articles.prepare import check, paragraphs
from ai.training.corpus.simple.pair import (
    COHORTS,
    EVALUATION,
    TRAINING,
    catalogue,
    folder,
)
from ai.training.corpus.simple.source import DEST, SIMPLE, assignments

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from typing import TextIO

    from ai.training.corpus.simple.pair import Pair

FIELDS = (
    "en.txt",
    "simple.txt",
    "simple.jsonl",
    "simple.all",
    "spans",
    "meta",
    "marks",
)


def selected_leads(
    wanted: dict[int, int], path: Path, original: str
) -> dict[int, bytes]:
    """Retain exactly the requested ordinals from each original English partition."""
    out: dict[int, bytes] = {}
    with (
        (path / f"{original}.ids").open("rb") as ids,
        (path / f"{original}.txt").open("rb") as leads,
    ):
        for i, (a, b) in enumerate(zip(ids, leads, strict=True)):
            if i in wanted:
                page = wanted[i]
                if int(a) != page or not b.endswith(b"\n") or b == b"\n":
                    raise ValueError("Unmatched English lead")
                out[page] = b[:-1]
    if len(out) != len(wanted):
        raise ValueError("Missing English page")
    return out


def ordinary(pairs: Iterable[Pair], path: Path) -> dict[int, bytes]:
    """Use only the source pages selected by the caller."""
    wanted: dict[str, dict[int, int]] = {s: {} for s in encyclopedia.SPLITS}
    for p in pairs:
        subset = wanted[p.original]
        if p.ordinal in subset:
            raise ValueError("Duplicate ordinary page")
        subset[p.ordinal] = p.en
    out: dict[int, bytes] = {}
    for original, pages in wanted.items():
        if pages:
            out.update(selected_leads(pages, path, original))
    return out


def bodies(pairs: dict[int, Pair], path: Path) -> Iterator[tuple[Pair, str]]:
    """Project only the Simple texts in this release and check their original titles."""
    db = import_module("duckdb")
    previous = 0
    with db.connect(
        config={
            "threads": 1,
            "temp_directory": str(DEST / "duck"),
            "memory_limit": "400MB",
        }
    ) as reader:
        reader.execute(
            """SELECT id::INTEGER, title, text
               FROM read_parquet(?)
               WHERE id::INTEGER IN (SELECT unnest(?::INTEGER[]))""",
            [str(path), list(pairs)],
        )
        while block := reader.fetchmany(500):
            for page, title, text in block:
                pair = pairs[page]
                if page <= previous or title != pair.simple_title:
                    raise ValueError("Unexpected Simple source order or title")
                previous = page
                yield pair, text


class Output:
    """Keep exact row correspondence among all files of one cohort and split."""

    def __init__(self, stack: ExitStack, base: Path, part: str) -> None:
        """Prepare empty streams even for partitions with no eligible pair."""
        base.mkdir(parents=True, exist_ok=True)
        self.streams: dict[str, TextIO] = {
            field: stack.enter_context(
                (base / f"{part}.{field}").open("w", encoding="utf-8", newline="\n")
            )
            for field in FIELDS
        }
        self.totals: Counter[str] = Counter()

    def add(self, pair: Pair, english: bytes, body: str, *, marked: bool) -> None:
        """Preserve the body verbatim in JSON and give each row a tokenized form."""
        rows = paragraphs(body)
        first = rows[0] if rows else ""
        if first != encyclopedia.tokenize(body.lstrip().partition("\n")[0]):
            raise ValueError("Simple opening boundary mismatch")
        ordinary_text = english.decode("utf-8")
        start = self.totals["paragraphs"]
        stop = start + len(rows)
        self.streams["en.txt"].write(ordinary_text + "\n")
        self.streams["simple.txt"].write(first + "\n")
        self.streams["simple.jsonl"].write(json.dumps(body, ensure_ascii=True) + "\n")
        self.streams["simple.all"].writelines(s + "\n" for s in rows)
        self.streams["spans"].write(f"{start}\t{stop}\n")
        self.streams["meta"].write(pair.meta() + "\n")
        self.streams["marks"].write("1\n" if marked else "0\n")
        self.totals["pairs"] += 1
        self.totals["blank"] += not first
        self.totals["paragraphs"] = stop
        self.totals["marked"] += marked
        self.totals["tokens_en"] += ordinary_text.count(" ") + 1
        self.totals["tokens_simple"] += first.count(" ") + 1 if first else 0
        self.totals["tokens_all"] += sum(1 + p.count(" ") for p in rows if p)
        self.totals["same_opening"] += ordinary_text.casefold() == first.casefold()


type Stats = dict[str, Counter[str]]


def assemble(
    pairs: dict[int, Pair], stage: Path, parts: tuple[str, ...], *, roster: bool
) -> Stats:
    """Consume one sequential English projection, then read the requested Simple pages."""
    english = ordinary(pairs.values(), encyclopedia.DEST)
    marked = assignments(roster=roster).ambiguous
    with ExitStack() as stack:
        tables = {
            (k, s): Output(stack, folder(stage, k), s) for k in COHORTS for s in parts
        }
        for pair, body in bodies(pairs, SIMPLE.path):
            tables[(pair.cohort, pair.part)].add(
                pair, english.pop(pair.en), body, marked=pair.simple in marked
            )
    if english:
        raise ValueError("Unpaired references remain")
    return {k + "/" + s: table.totals for (k, s), table in tables.items()}


def prepare(parts: tuple[str, ...], *, roster: bool = False) -> None:
    """Publish only completed files. Run the held-out phase separately."""
    check(SIMPLE.path, SIMPLE.digest)
    data = catalogue(roster=roster)
    pairs = {s: p for s, p in data.selected.items() if p.part in parts}
    with TemporaryDirectory(dir=DEST) as directory:
        stage = Path(directory)
        stats = assemble(pairs, stage, parts, roster=roster)
        for key, totals in stats.items():
            if totals["pairs"] != data.totals[key]:
                raise ValueError(f"Missing pairs in {key}")
        print(json.dumps(stats, sort_keys=True, indent=2), flush=True)
        for cohort in COHORTS:
            dest = folder(DEST, cohort)
            dest.mkdir(parents=True, exist_ok=True)
            for part in parts:
                for field in FIELDS:
                    name = f"{part}.{field}"
                    (folder(stage, cohort) / name).replace(dest / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("development", "evaluation"))
    parser.add_argument("--roster", action="store_true")
    args = parser.parse_args()
    prepare(TRAINING if args.phase == "development" else EVALUATION, roster=args.roster)
