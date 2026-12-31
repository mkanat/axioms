"""Find witnesses for description strings after the answers have been issued."""

from __future__ import annotations

import argparse
import codecs
import csv
import heapq
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.controls import description
from ai.training.descriptions.checks.exposure import Seen, Witness, present
from ai.training.descriptions.checks.ledger import read, read_pages, rule
from ai.training.descriptions.checks.requests import file_digest, location

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator, Sequence

    from ai.training.descriptions.checks.exposure import Index, Words
    from ai.training.descriptions.checks.ledger import Page


class Found(NamedTuple):
    """Compare a sequence to whole descriptions and all positions in three sources."""

    train_description: int
    inside_description: int
    prose: int
    local: int

    def fresh(self) -> bool:
        """Test a nonempty combination for absence in every source."""
        return not any(self)


class Pieces(NamedTuple):
    """Minimum number of written pieces and absence of individual components."""

    pieces: int
    absent_pair: int
    absent_word: int
    absent_letter: int


class Record(NamedTuple):
    """Keep facts about the answer separate from those about a proposed reply."""

    ordinal: int
    whole: Found
    top: int
    parts: Pieces


def alphabet(index: Index) -> set[str]:
    """Read the case-folded training spelling bytes without individual word objects."""
    chars: set[str] = set()
    data = index.spellings
    k = 1 << 20
    chunks = (data[i : i + k] for i in range(0, len(data), k))
    for s in codecs.iterdecode(chunks, "utf-8"):
        chars.update(set(s))
    return chars


class Search:
    """Reuse exact comparisons across repeated writing decisions."""

    def __init__(self, index: Seen) -> None:
        """Use the identical training index for both successful and failed answers."""
        self.seen = index
        self.seed: dict[Words, Witness] = {}
        self.allowed: Callable[[Words], bool] = lru_cache(maxsize=200_000)(
            self._observed
        )
        self.query: Callable[[Words], Witness] = lru_cache(maxsize=200_000)(
            index.observe
        )

    def _observed(self, words: Words) -> bool:
        return self.seen.description.contains(words) or self.seen.prose.contains(words)

    def find(self, words: Words, prose: Words) -> Found:
        """Return an all-zero placeholder when an answer is missing."""
        if not words:
            return Found(0, 0, 0, 0)
        w = self.seed.get(words) or self.query(words)
        return Found(*w, int(present(words, prose)))

    def remainder(self, words: Words, prose: Words, prefix: Words) -> Found:
        """Search each visible row separately, never across the boundary."""
        found = self.find(words, prose)
        return found._replace(local=1) if present(words, prefix) else found

    def common(self) -> set[Words]:
        """Take ten training wordings, settling frequency ties at the earliest article."""
        rank = self.seen.rank
        candidates = ((-rank[i + 1], rank[i]) for i in range(0, len(rank), 2))
        return {
            tuple(description(self.seen.description, p).split())
            for _, p in heapq.nsmallest(10, candidates)
        }


def fragments(width: int, check: Callable[[int, int], bool]) -> int:
    """Take a longest permitted interval at each new starting position.

    Each subinterval of a witnessed interval is witnessed. Replacing the first
    part of an optimal cover with this longest one therefore leaves a suffix
    covered by at most the same number of other parts. Induction gives a minimum.
    Zero signals that at least one position has no possible source.
    """
    first = n = 0
    while first < width:
        stop = first
        while stop < width and check(first, stop + 1):
            stop += 1
        if stop == first:
            return 0
        first = stop
        n += 1
    return n


def split_words(
    search: Search, letters: set[str], words: Words, prose: Words
) -> Pieces:
    """Account for each word even when one or more are unavailable."""

    def has(i: int, j: int) -> bool:
        seq = words[i:j]
        return present(seq, prose) or search.allowed(seq)

    n = len(words)
    pieces = fragments(n, has)
    gap = any(not has(i, i + 2) for i in range(n - 1))
    missing = any(not has(i, i + 1) for i in range(n))
    if bool(pieces) == missing:
        raise ValueError("Inconsistent assembly")
    fresh = set("".join(words)) - letters
    unseen = bool(fresh and fresh - set("".join(prose)))
    return Pieces(pieces, int(gap), int(missing), int(unseen))


def examine(search: Search, pages: Sequence[Page]) -> Iterator[Record]:
    """Keep one position in each contributing training source, if present."""
    letters = alphabet(search.seen.description) | alphabet(search.seen.prose)
    top = search.common()
    for p in pages:
        w = search.find(p.label, p.paragraph)
        parts = Pieces(int(bool(p.label)), 0, 0, 0)
        if p.label and w.fresh():
            parts = split_words(search, letters, p.label, p.paragraph)
            if parts.pieces == 1:
                raise ValueError(("Missed a complete match", p.ordinal))
        yield Record(p.ordinal, w, int(p.label in top), parts)


def targets(search: Search, pages: Sequence[Page], dest: Path) -> None:
    """Publish separate whole and continuation checks with article ordinals."""
    with TemporaryDirectory(dir=dest.parent) as temp:
        full, tails = Path(temp) / "whole", Path(temp) / "prefix"
        with full.open("w", encoding="ascii") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(["ordinal", *Found._fields, "top", *Pieces._fields])
            for r in examine(search, pages):
                writer.writerow([r.ordinal, *r.whole, r.top, *r.parts])
        full.replace(dest)
        print(dest, "ready", flush=True)
        with tails.open("w", encoding="ascii") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(["ordinal", "cut", *Found._fields])
            for p in pages:
                for k in p.cuts(partial=True):
                    tail = p.label[k:]
                    prefix = p.label[:k]
                    a = search.remainder(tail, p.paragraph, prefix)
                    writer.writerow([p.ordinal, k, *a])
        out = dest.with_suffix(".prefix.tsv")
        tails.replace(out)
        print(out, "ready", flush=True)


def records(path: Path, pages: Sequence[Page]) -> list[Record]:
    """Match each held-out label with the correct exposure facts."""
    all_rows = []
    with path.open(encoding="ascii") as f:
        rows = csv.reader(f, delimiter="\t")
        if next(rows) != ["ordinal", *Found._fields, "top", *Pieces._fields]:
            raise ValueError("Unexpected columns")
        for p, row in zip(pages, rows, strict=True):
            values = list(map(int, row))
            if values[0] != p.ordinal:
                raise ValueError("Exposure order")
            all_rows.append(
                Record(values[0], Found(*values[1:5]), values[5], Pieces(*values[6:]))
            )
    return all_rows


def suffixes(path: Path, pages: Sequence[Page]) -> Iterator[Found]:
    """Read exposures for each remainder supplied as a separate problem."""
    with path.open(encoding="ascii") as f:
        rows = csv.reader(f, delimiter="\t")
        if next(rows) != ["ordinal", "cut", *Found._fields]:
            raise ValueError("Unexpected columns")
        for p in pages:
            for k in p.cuts(partial=True):
                i, j, *fields = map(int, next(rows))
                if (i, j) != (p.ordinal, k):
                    raise ValueError("Wrong tail")
                yield Found(*fields)
        if next(rows, None) is not None:
            raise ValueError("More tails than expected")


def predictions(
    search: Search,
    pages: Sequence[Page],
    answers: Path,
    dest: Path,
    *,
    partial: bool = False,
) -> None:
    """Record exposure for every proposed full answer. Keep invalid states separate."""
    stream = read(answers, pages, partial=partial)
    with TemporaryDirectory(dir=dest.parent) as temp:
        path = Path(temp) / "exposure"
        with path.open("w", encoding="ascii") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(
                [
                    "ordinal",
                    "cut",
                    *Found._fields,
                    *("truth_" + s for s in Found._fields),
                    *("remainder_" + s for s in Found._fields if partial),
                ]
            )
            for p in pages:
                truth = search.find(p.label, p.paragraph)
                for k in p.cuts(partial=partial):
                    a = next(stream)
                    proposal = () if a.state == "pass" else p.label[:k] + a.words
                    w = search.find(proposal, p.paragraph)
                    row = [p.ordinal, k, *w, *truth]
                    if partial:
                        row.extend(search.remainder(a.words, p.paragraph, p.label[:k]))
                    writer.writerow(row)
            if next(stream, None) is not None:
                raise ValueError("Excess replies")
        path.replace(dest)
        dest.with_suffix(".sha256").write_text(
            "".join(f"{file_digest(f)}  {f}\n" for f in (answers, dest)),
            encoding="utf-8",
        )
        print(dest, "ready", flush=True)


def run(split: str, files: list[Path], *, pilot: bool, partial: bool) -> None:
    """Generate exposure ledgers without putting them in the writer directory."""
    base = location(split, pilot=pilot)
    pages = list(read_pages(split, pilot=pilot))
    search = Search(Seen(pilot=pilot))
    if not files:
        targets(search, pages, base / f"{split}.truth.tsv")
    else:
        for p, r in zip(
            pages, records(base / f"{split}.truth.tsv", pages), strict=True
        ):
            if p.label:
                search.seed[p.label] = Witness(*r.whole[:3])
        if partial:
            keys = (p.label[k:] for p in pages for k in p.cuts(partial=True))
            tails = suffixes(base / f"{split}.truth.prefix.tsv", pages)
            for tail, seen in zip(keys, tails, strict=True):
                if tail:
                    w = Witness(*seen[:3])
                    if search.seed.setdefault(tail, w) != w:
                        raise ValueError("Conflicting training positions")
    for path in files:
        name = rule(path, split, partial=partial)
        suffix = ".prefix" if partial else ""
        predictions(
            search,
            pages,
            path,
            base / f"{split}.{name}{suffix}.exposure.tsv",
            partial=partial,
        )


if __name__ == "__main__":
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("split", choices=("dev", "test"))
    command.add_argument(
        "files",
        nargs="*",
        type=Path,
        help="Use no files to write the common reference ledgers",
    )
    command.add_argument("--pilot", action="store_true")
    command.add_argument("--prefix", action="store_true")
    args = command.parse_args()
    run(args.split, args.files, pilot=args.pilot, partial=args.prefix)
