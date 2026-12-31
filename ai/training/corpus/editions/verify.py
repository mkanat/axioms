"""Read each PG-19 witness again from original rows and cross-check the internal screens."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.editions import books, literal
from ai.training.corpus.editions.lookup import DEST, EDITIONS
from ai.training.corpus.editions.overlap import (
    MINIMUM,
    letters,
    matches,
    overlaps,
    projected,
)
from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from ai.training.corpus.editions.overlap import Match, Words


def verify_hit(h: Match, target: Words, source: Words) -> None:
    """Require complete identity and a maximal run at the marked location."""
    i, j, w = h.start, h.position, h.count
    if (
        w < min(MINIMUM, len(target))
        or i < 0
        or j < 0
        or i + w > len(target)
        or j + w > len(source)
    ):
        raise ValueError(f"Invalid hit {h}")
    if target[i : i + w] != source[j : j + w]:
        raise ValueError(f"Disagreement at {h}")
    left = i and j and target[i - 1] == source[j - 1]
    right = (
        i + w < len(target) and j + w < len(source) and target[i + w] == source[j + w]
    )
    if left or right:
        raise ValueError(f"Run extends beyond {h}")


def witnesses(
    *, include_literal: bool
) -> dict[int, list[tuple[str, Match, Words, bool]]]:
    """Index each target by its claimed PG-19 source row."""
    evidence: dict[int, list[tuple[str, Match, Words, bool]]] = defaultdict(list)
    for split in ("dev", "test"):
        words = {(v.row, v.edition): v.words for v in projected(split)}
        for h in overlaps(split, "pg19"):
            evidence[h.source].append((split, h, words[(h.row, h.edition)], False))
        if include_literal:
            tokens = {
                (v.row, v.edition): v.words for v in projected(split, literal=True)
            }
            for h in literal.read(split, "pg19"):
                evidence[h.source].append((split, h, tokens[(h.row, h.edition)], True))
    return evidence


def pg19(*, include_literal: bool) -> None:
    """Read the PG-19 text and book IDs directly. Do not use the stream index."""
    evidence = witnesses(include_literal=include_literal)
    checked: Counter[str] = Counter()
    complete: dict[str, Counter[str]] = defaultdict(Counter)
    with (
        (ROOT / "pg19" / "train.txt").open("rb") as sources,
        (ROOT / "pg19" / "train.ids").open("rb") as books_file,
    ):
        for i, (line, tag) in enumerate(zip(sources, books_file, strict=True)):
            if i not in evidence:
                continue
            full = tuple(line.decode("utf-8").casefold().split())
            source = letters(full)
            for split, h, t, exact in evidence.pop(i):
                verify_hit(h, t, full if exact else source)
                if exact:
                    if h.count != len(t):
                        raise ValueError("Incomplete literal hit")
                    checked["literal"] += 1
                    continue
                checked[split] += 1
                if h.count == len(t):
                    complete[split][tag.decode("utf-8").strip()] += 1
    if include_literal:
        print(checked["literal"], "literal PG witnesses")
    if evidence:
        raise ValueError("PG-19 witness out of range")
    for split in ("dev", "test"):
        print(
            split,
            checked[split],
            "PG witnesses",
            complete[split].total(),
            "complete",
            complete[split].most_common(5),
        )


def replay(split: str, source: str) -> None:
    """Cross-check hits, absences, longest lengths and tie decisions."""
    with TemporaryDirectory(dir=DEST) as temp:
        scratch = Path(temp)
        books.stream(source, scratch)
        hits, _, _ = books.scan(list(projected(split)), scratch, scratch)
    expected = list(overlaps(split, source))
    observed = []
    for hit in hits:
        if not hit:
            continue
        row, edition = divmod(hit.source, len(EDITIONS))
        observed.append(hit._replace(source=row, version=EDITIONS[edition]))
    if expected != observed:
        raise ValueError(f"Overlaps differ for {split} and {source}")
    print(split, source, len(hits), "queries", len(observed), "verified", flush=True)


def exact(split: str, source: str) -> None:
    """Use the Python search to verify the C++ literal screen."""
    targets = list(projected(split, literal=True))
    lengths = {(v.row, v.edition): len(v.words) for v in targets}
    found = matches(targets, projected(source, literal=True))
    complete = [h for h in found if h.count == lengths[(h.row, h.edition)]]
    if complete != literal.read(split, source):
        raise ValueError(f"Different complete matches for {split} and {source}")
    print(split, source, len(complete), "literal matches verified", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--books",
        action="store_true",
        help="Also read all PG-19 training text and check every recorded witness",
    )
    parser.add_argument("--literal", action="store_true")
    args = parser.parse_args()
    for pair in (("dev", "train"), ("test", "train"), ("test", "dev")):
        replay(*pair)
        if args.literal:
            exact(*pair)
    if args.books:
        pg19(include_literal=args.literal)
