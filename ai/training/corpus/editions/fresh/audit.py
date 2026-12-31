"""Reconcile all source lines, exclusions and retained records independently."""

from __future__ import annotations

import re
from collections import Counter
from itertools import groupby, pairwise
from typing import TYPE_CHECKING
from zipfile import ZipFile

from ai.training.corpus.editions import archive, lookup, plain
from ai.training.corpus.editions.fresh import divisions, prepare, source
from ai.training.corpus.editions.fresh.lookup import DEST, EDITIONS, rows
from ai.training.corpus.editions.lookup import BOOKS, SPLITS, Ref, partition
from ai.training.corpus.encyclopedia import tokenize

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Export = dict[Ref, tuple[int, str]]
REASONS = ("chapter", "final", "adjacent", "shift")


def marked(book: str, data: str) -> Iterator[tuple[Ref, int, str]]:
    """Read the simpler one-line format of these two USFM exports directly."""
    lines = data.splitlines()
    if not lines or lines[0].split()[:2] != [r"\id", book]:
        raise ValueError(f"Wrong book {book}")
    chapter = verse = 0
    for i, line in enumerate(lines, 1):
        if line.startswith(r"\c "):
            if chapter and not verse:
                raise ValueError(f"Empty chapter in {book} at line {i}")
            chapter += 1
            if int(line[3:]) != chapter or i == len(lines) or lines[i].strip() != r"\p":
                raise ValueError(f"Unexpected chapter in {book} at line {i}")
            verse = 0
        elif line.startswith(r"\v "):
            verse += 1
            _, number, text = line.split(" ", 2)
            if not chapter or int(number) != verse:
                raise ValueError(f"Unexpected division in {book} at line {i}")
            raw = text.strip().replace(r"\add ", "[").replace(r"\add*", "]")
            if "\\" in raw:
                raise ValueError(f"Unexpected markup in {book} at line {i}")
            yield Ref(book, chapter, verse), i, raw
        elif chapter and (line.strip() != r"\p" or not lines[i - 2].startswith(r"\c ")):
            raise ValueError(f"Unexpected line {i} in {book}")
    if not verse:
        raise ValueError(f"Empty book or chapter in {book}")


def check_exports(edition: str, root: Path) -> Export:
    """Compare the actual strings before tokenization and retain their locations."""
    name = source.SOURCES[edition]
    result: Export = {}
    with (
        ZipFile(source.fetch(name, "vpl", root)) as vpl,
        ZipFile(source.fetch(name, "usfm", root)) as usfm,
    ):
        names = archive.filenames(name, "usfm", usfm)
        original = (
            record
            for book in BOOKS
            for record in marked(book, usfm.read(names[book]).decode("utf-8-sig"))
        )
        lines = vpl.read(f"{name}_vpl.txt").decode("utf-8-sig").splitlines()
        for (ref, n, text), line in zip(original, lines, strict=True):
            code, number, words = line.split(" ", 2)
            chapter, verse = number.split(":")
            key = Ref(plain.USFM.get(code, code), int(chapter), int(verse))
            if key != ref or key in result or words.strip() != text:
                raise ValueError(f"Raw export disagreement for {edition} at {ref}")
            result[key] = n, tokenize(words.replace("[", "").replace("]", ""))
    return result


def check_rows(
    split: str, prior: dict[Ref, int], tables: dict[str, Export], root: Path
) -> set[Ref]:
    """Check every original index, spelling, source line and layout marker."""
    kept: set[Ref] = set()
    tokens: Counter[str] = Counter()
    with (
        (root / f"{split}.original.tsv").open(encoding="utf-8") as indices,
        (root / f"{split}.lines.tsv").open(encoding="utf-8") as lines,
        (root / f"{split}.breaks.tsv").open(encoding="utf-8") as breaks,
    ):
        for row, index, locations in zip(
            rows(split, root=root), indices, lines, strict=True
        ):
            if prior.get(row.ref) != int(index):
                raise ValueError(f"Wrong original row at {row.ref}")
            kept.add(row.ref)
            for e, line in zip(EDITIONS, locations.split(), strict=True):
                n, words = tables[e][row.ref]
                if n != int(line) or words != " ".join(row.text[e]):
                    raise ValueError(f"Wrong source for {e} at {row.ref}")
                if row.ref.verse == 1:
                    marker = f"{row.row}\t{e}\t0\t{n - 1}\tp\n"
                    if breaks.readline() != marker:
                        raise ValueError(f"Wrong paragraph at {row.ref}")
                tokens[e] += len(row.text[e])
        if breaks.readline():
            raise ValueError("Extra paragraph marker")
    print(
        split,
        "kept",
        len(kept),
        "books",
        len({r.book for r in kept}),
        "chapters",
        len({r[:2] for r in kept}),
        "tokens",
        *(tokens[e] for e in EDITIONS),
    )
    return kept


def singles(text: dict[int, str]) -> dict[int, set[str]]:
    """Create a set of chapter-unique runs for each verse."""
    words = {v: re.findall(r"[a-z]+", line.casefold()) for v, line in text.items()}
    counts = Counter(w for tokens in words.values() for w in tokens)
    return {v: {w for w in tokens if counts[w] == 1} for v, tokens in words.items()}


def replay(
    split: str, baseline: Path, tables: dict[str, Export], changed: set[tuple[str, int]]
) -> set[str]:
    """Exhaust all within-chapter pairs by intersecting sets at each address."""
    result: set[str] = set()
    records = lookup.rows(split, divisions.WITNESSES, baseline)
    for (book, c), group in groupby(records, key=lambda r: r.ref[:2]):
        if (book, c) in changed:
            continue
        chapter = list(group)
        witnesses = [
            singles({r.ref.verse: " ".join(r.text[e]) for r in chapter})
            for e in divisions.WITNESSES
        ]
        for e, table in tables.items():
            main = singles({r.ref.verse: table[r.ref][1] for r in chapter})
            counts: dict[tuple[int, int], int] = {}
            flagged: set[tuple[int, int]] = set()
            for i, words in main.items():
                for j in main:
                    sizes = [len(words & other[j]) for other in witnesses]
                    counts[(i, j)] = sum(sizes)
                    if abs(i - j) == 1 and max(sizes) >= 2:
                        flagged.add((i, j))
            for (i, j), n in counts.items():
                if n <= max(1, counts[(i, i)]):
                    continue
                following = counts.get((i + 1, j + 1), 0)
                if following > max(1, counts.get((i + 1, i + 1), 0)):
                    flagged.update(((i, j), (i + 1, j + 1)))
            for i, j in flagged:
                fields = (book, c, i, e, j, counts[(i, j)], counts[(i, i)])
                result.add("\t".join(map(str, fields)))
    return result


def exclusions(split: str, root: Path) -> dict[Ref, set[str]]:
    """Check the drift ledger against the excluded endpoints."""
    rejected: dict[Ref, set[str]] = {}
    with (root / f"{split}.excluded.tsv").open(encoding="utf-8") as data:
        for line in data:
            book, c, v, *reasons = line.split()
            ref = Ref(book, int(c), int(v))
            if ref in rejected or partition(book) != split or not reasons:
                raise ValueError(f"Invalid exclusion at {ref}")
            rejected[ref] = set(reasons)
    shifted: set[Ref] = set()
    with (root / f"{split}.drift.tsv").open(encoding="utf-8") as records:
        for line in records:
            book, c, v, edition, other, count, same = line.split()
            if edition not in EDITIONS or v == other or int(count) < 2 or int(same) < 0:
                raise ValueError(f"Invalid alert in {split}")
            shifted.update(Ref(book, int(c), int(i)) for i in (v, other))
    if shifted != {r for r, reasons in rejected.items() if "shift" in reasons}:
        raise ValueError("Drift endpoints do not match exclusions")
    return rejected


def boundaries(
    original: set[Ref], changed: set[tuple[str, int]], rejected: dict[Ref, set[str]]
) -> None:
    """Check final numbers and the rows on either side of a changed chapter."""
    ordered = sorted(original, key=Ref.key)
    final = {ordered[-1]}
    adjacent: set[Ref] = set()
    for a, b in pairwise(ordered):
        if a.book != b.book:
            final.add(a)
        elif a.chapter != b.chapter:
            if a[:2] in changed:
                adjacent.add(b)
            if b[:2] in changed:
                adjacent.add(a)
    for code, expected in (("final", final), ("adjacent", adjacent)):
        if expected != {r for r, flags in rejected.items() if code in flags}:
            raise ValueError(f"Incorrect {code} exclusions")


def run(root: Path = DEST, baseline: Path = lookup.DEST) -> None:
    """Account for the entire union and all disagreements in chapter coverage."""
    tables = {e: check_exports(e, root) for e in EDITIONS}
    for e, table in tables.items():
        print(e, len(table), "raw pairs agree")
    print("exclusion counts use this order", *REASONS)
    for split in SPLITS:
        prior, omitted = prepare.original(split, baseline)
        kept = check_rows(split, prior, tables, root)
        rejected = exclusions(split, root)
        original = prior.keys() | omitted
        union = set(original)
        raw: list[int] = []
        changed: set[tuple[str, int]] = set()
        for e, table in tables.items():
            supplied = {r for r in table if partition(r.book) == split}
            raw.append(len(supplied))
            union.update(supplied)
            changed.update(r[:2] for r in supplied ^ original)
            if original - supplied != {
                r for r, flags in rejected.items() if f"missing-{e}" in flags
            }:
                raise ValueError(f"Incorrect missing numbers for {e}")
        if union != kept | rejected.keys() or kept & rejected.keys():
            raise ValueError("Incomplete or overlapping coverage")
        if omitted != {r for r, flags in rejected.items() if "prior" in flags}:
            raise ValueError("Changed earlier exclusions")
        if union - original != {r for r, flags in rejected.items() if "extra" in flags}:
            raise ValueError("Incorrect extra numbers")
        if {r for r in original if r[:2] in changed} != {
            r for r, flags in rejected.items() if "chapter" in flags
        }:
            raise ValueError("Changed chapter inventory")
        boundaries(original, changed, rejected)
        alerts = (root / f"{split}.drift.tsv").read_text(encoding="utf-8").splitlines()
        if len(alerts) != len(set(alerts)) or set(alerts) != replay(
            split, baseline, tables, changed
        ):
            raise ValueError("Displacement replay disagrees")
        counts = Counter(
            next(reason for reason in REASONS if reason in rejected[r])
            for r in prior.keys() - kept
        )
        print(
            split,
            "raw",
            *raw,
            "union",
            len(union),
            "prior",
            len(omitted),
            "extra",
            len(union - original),
            "different chapters",
            len(changed),
            "alerts",
            len(alerts),
            "new exclusions",
            *(counts[k] for k in REASONS),
        )
    for name, expected in source.checksums("prepared.sha256").items():
        if source.digest(root / name) != expected:
            raise ValueError(f"Unexpected digest of {name}")


if __name__ == "__main__":
    run()
