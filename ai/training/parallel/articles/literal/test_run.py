"""Check every prediction against an independent scan of small training rows."""

from __future__ import annotations

import tempfile
import unittest
from collections import Counter
from itertools import product
from pathlib import Path

from ai.training.completion.index import build
from ai.training.parallel.articles.literal.audit import audit, proposals
from ai.training.parallel.articles.literal.run import DEST, NAMES, predict
from ai.training.parallel.articles.origins import END, LIMIT, Prompt

type Row = tuple[str, ...]


def align(rows: list[Row], start: Row, limit: int) -> tuple[int, list[Row]]:
    """Try all eligible widths in descending order using plain equality."""
    for width in range(min(limit, len(start)), 0, -1):
        witnesses: list[Row] = []
        support: set[int] = set()
        for i, row in enumerate(rows):
            for cut in range(width, len(row) + 1):
                if row[cut - width : cut] == start[-width:]:
                    support.add(i)
                    witnesses.append((*row[cut:], END)[:LIMIT])
        if witnesses and (width <= 3 or len(support) >= 2):
            return width, witnesses
    return 0, []


def expected(rows: list[Row], start: Row, limit: int) -> tuple[int, str, str]:
    """Resolve ties by the first appearance in plain row and position order."""
    width, witnesses = align(rows, start, limit)
    if not witnesses:
        return 0, "", ""
    whole = Counter(witnesses).most_common(1)[0][0]
    greedy: list[str] = []
    for _ in range(LIMIT):
        _, current = align(rows, start + tuple(greedy), limit)
        word = Counter(seq[0] for seq in current).most_common(1)[0][0]
        greedy.append(word)
        if word == END:
            break
    return width, " ".join(greedy), " ".join(whole)


def _check(actual: object, expected: object, start: Row = ()) -> None:
    if actual != expected:
        raise AssertionError(f"For {start!r} expected {expected}, got {actual}")


def _attestation(rows: list[Row], openings: list[Prompt], target: Path) -> None:
    occurrences = Counter(
        (*row, END)[begin:end]
        for row in rows
        for begin in range(len(row) + 1)
        for end in range(begin + 1, len(row) + 2)
    )
    report = target.with_suffix(".support.tsv").read_text(encoding="utf-8").splitlines()
    for proposal, line in zip(proposals(openings, target), report[1:], strict=True):
        answer = proposal.answer
        combined = proposal.suffix + answer
        supported = [
            k
            for k in range(len(proposal.suffix) + 1)
            if occurrences[combined[-len(answer) - k :]]
        ]
        _check(
            list(map(int, line.split()[-3:])),
            [occurrences[answer], occurrences[combined], max(supported, default=-1)],
            combined,
        )


def _run(parts: list[list[str]], openings: list[Prompt]) -> tuple[list[str], list[str]]:
    DEST.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST) as tmp:
        folder = Path(tmp)
        indices: list[Path] = []
        for i, part in enumerate(parts):
            source = folder / "text"
            # Start a paragraph just before the first 2**20-position read
            # boundary so an anchor or its continuation straddles blocks.
            padding = "\n" * ((1 << 20) - 2 - (3, 1, 2)[i])
            source.write_text(padding + "\n".join(part) + "\n", encoding="utf-8")
            indices.append(folder / str(i))
            build(source, indices[-1])
        target = folder / "results.tsv"
        predict(openings, indices, target)
        audit(openings, indices, target)
        _attestation(
            [tuple(line.casefold().split()) for part in parts for line in part],
            openings,
            target,
        )
        results = target.read_text(encoding="utf-8").splitlines()
        widths = (
            target.with_suffix(".widths.tsv").read_text(encoding="utf-8").splitlines()
        )
    return results, widths


class DirectTest(unittest.TestCase):
    """Compare exact matching, stopping, deduplication and all fallback cases."""

    def test_all(self) -> None:
        """Include repeated contexts within one row and across separate parts."""
        parts = [
            [
                "A b c x here .",
                "other b c x there .",
                "again a b c y gone",
                "one a b c x in summer",
                "two a b c y gone",
                "Straße three",
                "rare a b c w rare a b c w",
                "start A",
                "b c end",
                "At sunrise we saw the bright red kite .",
                "At the old mill stood a white stone tower .",
                "Near the old mill lay a broken red cart .",
            ],
            [
                "differing local IDs",
                "three a b c z in summer",
                "four a b c x next",
                "start",
                "q r s p q r s p q r s z",
                "first 1 2 3 4 5 6 7 8 9 10 11 12 last",
                "A dog chased the bright red fox .",
                "At the old mill stood a white stone cross .",
                "Beyond the old mill lay a broken red cart .",
            ],
            [
                "start a b c z in summer",
                "later 1 2 3 4 5 6 7 8 9 10 11 12 next",
                "another q r s d",
                "a b",
                "a b",
                "a b c x next",
                "A child followed the bright red fox .",
                "Behind the old mill lay a broken red cart .",
            ],
        ]
        rows = [tuple(line.casefold().split()) for part in parts for line in part]
        starts: list[Row] = [
            tuple(line.split())
            for line in (
                "rare a b c",
                "first 1 2 3 4 5 6 7 8 9 10 11 12",
                "unseen unseen STRASSE",
                "start a b c",
                "AB q r s",
                "a b c x",
                "before z in summer",
                "start a b",
                "At sunrise we",
                "At the old",
            )
        ]
        starts.extend(product(("a", "b", "c", "?", "x"), repeat=3))
        openings = [Prompt("ignore", k, s, -1, (), ()) for k, s in enumerate(starts)]
        results, widths = _run(parts, openings)
        _check(results[0].split("\t"), ["row", "cut", *NAMES])
        for prompt, result, trace in zip(
            openings, results[1:], widths[1:], strict=True
        ):
            start = tuple(w.casefold() for w in prompt.start)
            with self.subTest(start=start):
                local, greedy, whole = expected(rows, start, 3)
                long, greedy_long, whole_long = expected(rows, start, 12)
                key = [str(prompt.row), str(len(start))]
                _check(
                    result.split("\t"),
                    [*key, greedy, greedy_long, whole, whole_long],
                    start,
                )
                _check(trace.split("\t"), [*key, str(local), str(long)], start)
