"""Replay a sample of all comparisons by direct signed offsets and label lookups."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.corpus.links.lookup import Link, References
from ai.training.prose.opening.interior.audit import ballots
from ai.training.prose.opening.interior.meaning.ledger import (
    EXACT,
    INTERVAL,
    OFFER,
    SLOT,
    Question,
    Reference,
    questions,
    winners,
)
from ai.training.prose.opening.interior.meaning.report import sets, varied
from ai.training.prose.opening.interior.meaning.run import FOLDER
from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.ledger import Matrix, Text, mapped, numbers

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.opening.interior.audit import Ballot
    from ai.training.prose.opening.ledger import Tokens

type Targets = dict[tuple[int, int], tuple[Question, list[Reference]]]


def examples(split: str, old: Path) -> tuple[set[int], Targets]:
    """Include every 997th opening and the first 24 diverse comparisons of each kind."""
    jobs = {b.number for j, b in enumerate(ballots(old)) if j % 997 == 0}
    file = FOLDER / f"{split}.labels"
    counts: Counter[str] = Counter()
    for q, v in questions(file):
        if q.flags & EXACT:
            for label, options in sets(q, v):
                if counts[label] < 24 and varied(options):
                    jobs.add(q.number)
                    counts[label] += 1
        if sum(counts.values()) == 96:
            break
    expected = {
        (q.number, q.position): (q, v) for q, v in questions(file) if q.number in jobs
    }
    return jobs, expected


def pool(
    folder: Path, split: str, old: Path, jobs: set[int]
) -> Iterator[tuple[Ballot, Tokens]]:
    """Obtain the original training addresses in recorded opening order."""
    sites = numbers(folder / f"{split}.ties")
    i = 0
    for b in ballots(old):
        if b.number in jobs:
            while sites[i] < b.number:
                i += 2 + sites[i + 1]
            if sites[i] != b.number:
                raise ValueError("Missing tie")
            yield b, tuple(sites[i + 2 : i + 2 + sites[i + 1]])


def score(x: Tokens, y: Tokens, i: int, j: int, best: int) -> Tokens:
    """Move each position to zero and compare all nonzero signed offsets."""
    offsets = range(-i, len(x) - i)
    same = {h for h in offsets if h and 0 <= j + h < len(y) and x[i + h] == y[j + h]}
    opposite = {
        h for h in offsets if h and 0 <= j - h < len(y) and x[i + h] == y[j - h]
    }
    mass = (Counter(x) & Counter(y)).total() - 1
    return (
        mass,
        len(same),
        len(opposite),
        len(same & {-1, 1}),
        len(opposite & {-1, 1}),
        best,
        abs(len(x) - len(y)),
    )


class Replay:
    """Use direct occurrence coordinates, excluding any unknown training destination titles."""

    def __init__(
        self, root: Path, folder: Path, split: str, labels: References, checks: Targets
    ) -> None:
        """Map text and labels independently from both C++ stages."""
        current = root / "prose" / split
        self.matrix = Matrix(folder)
        self.train = Text(root / "links" / "index")
        self.target = Text(current)
        self.pages = numbers(current / "pages")
        self.train_pages = numbers(root / "prose" / "train" / "pages")
        self.rows = numbers(root / "prose" / "overlap" / f"{split}.rows")
        self.letters = mapped(folder / f"{split}.letters")
        self.links = mapped(root / "links" / "train.links.tsv")
        self.index = mapped(root / "links" / "train.links.idx").cast("Q")
        self.checks = checks
        self.labels = labels
        self.n_slots = self.n_pairs = self.n_links = 0

    def donors(self, row: int) -> list[Link]:
        """Use the TSV fields and no global table of unobserved destinations."""
        a, b = self.index[row : row + 2]
        return [
            Link(*map(int, r.split(b"\t")))
            for r in self.links[a:b].tobytes().splitlines()
        ]

    def labels_at(self, b: Ballot, p: int, offers: list[Tokens]) -> None:
        """Check label starts, exact displays, articles and exposure summaries."""
        label = next(
            (
                v
                for v in self.labels.links(b.row)
                if v.start == p and v.stop <= b.cut - b.z
            ),
            None,
        )
        if label is None:
            if (b.number, p) in self.checks:
                raise ValueError("Extra attached label")
            return
        self.n_links += 1
        q, items = self.checks.pop((b.number, p))
        clear = not any(self.rows[2 * b.row : 2 * b.row + 2])
        lead = not b.row or self.pages[b.row] != self.pages[b.row - 1]
        flags = (
            (self.labels.target(label.target).page is not None) + 2 * clear + 4 * lead
        )
        x = tuple(self.target.row(b.row)[p : label.stop])
        expected = Question(
            b.number,
            b.row,
            p,
            self.pages[b.row],
            x[0],
            len(x),
            label.target,
            flags,
            len(offers),
        )
        if q != expected:
            raise ValueError((b.number, p, "Wrong label on prompt"))
        for u, row in zip(offers, items, strict=True):
            train = self.matrix.site(u[0])
            at = u[1] - self.train.starts[train.row]
            v = next(
                (
                    a
                    for a in self.donors(train.row)
                    if a.start == at and a.stop <= train.cut - b.z
                ),
                None,
            )
            y = tuple(self.train.row(train.row)[at : v.stop]) if v else ()
            want = (
                *u,
                train.row,
                self.train_pages[train.row],
                v.target if v else 0,
                len(y),
                int(y == x),
            )
            if row != want:
                raise ValueError((b.number, p, "Wrong training label"))
        for _, alternatives in sets(q, items):
            if alternatives:
                direct = [
                    max(alternatives, key=lambda r, j=j: r.ranks()[j])
                    for j in range(len(items[0].ranks()))
                ]
                if direct != winners(alternatives):
                    raise ValueError("Incorrect maximum")

    def compare(
        self, b: Ballot, ids: Tokens, actual: dict[int, tuple[int, list[Tokens]]]
    ) -> None:
        """Derive each score independently by summing matching signed positions."""
        start = b.width + b.a
        x = tuple(self.target.row(b.row, b.cut)[start : -b.z])
        positions: dict[int, dict[int, Tokens]] = {
            i: {} for i, word in enumerate(x) if self.letters[word]
        }
        candidates = {k: self.matrix.site(k) for k in ids}
        markers = tuple(range(-1, -b.width - 1, -1))
        proposals = {
            k: v.answer(self.train, markers, b.width) for k, v in candidates.items()
        }
        votes = Counter(proposals.values())
        if max(votes.values()) != b.top:
            raise ValueError("Changed leaders")
        for k, v in candidates.items():
            first = v.width + b.a
            y = tuple(self.train.row(v.row, v.cut)[first : -b.z])
            if not y:
                continue
            matches = Counter(
                j - i for i, word in enumerate(x) for j, w in enumerate(y) if word == w
            )
            if not matches:
                continue
            best = max(matches.values())
            flags = (votes[proposals[k]] == b.top) + 2 * (k == b.sites[1])
            for i, seen in positions.items():
                for j, word in enumerate(y):
                    at = self.train.starts[v.row] + first + j
                    if word == x[i] and at not in seen:
                        seen[at] = (k, at, flags, *score(x, y, i, j, best))
        if len(positions) != len(actual):
            raise ValueError("Changed alphabetic start count")
        for i, seen in positions.items():
            location = start + i
            offers = list(seen.values())
            if actual[location] != (x[i], offers):
                raise ValueError((b.number, location, "Changed offers"))
            self.n_slots += 1
            self.n_pairs += len(offers)
            self.labels_at(b, location, offers)


def stream(
    path: Path, jobs: set[int]
) -> Iterator[tuple[int, dict[int, tuple[int, list[Tokens]]]]]:
    """Read only the needed records from the earlier unsigned placement stream."""
    raw = mapped(path)
    offset = 0
    while offset < len(raw):
        q, *_, n = INTERVAL.unpack_from(raw, offset)
        offset += INTERVAL.size
        rows = {}
        for _ in range(n):
            i, word, count = SLOT.unpack_from(raw, offset)
            offset += SLOT.size
            end = offset + count * OFFER.size
            if q in jobs:
                rows[i] = (word, list(OFFER.iter_unpack(raw[offset:end])))
            offset = end
        if q in jobs:
            yield q, rows
    if offset != len(raw):
        raise ValueError("Invalid stream length")


def run(split: str) -> None:
    """Require identical ballot order, scores and references in both passes."""
    root, folder, prior = directories("full")
    old = prior / f"{split}.ballots"
    jobs, checks = examples(split, old)
    original = pool(folder, split, old, jobs)
    samples = stream(FOLDER / f"{split}.align", jobs)
    checked = 0
    with References(split) as labels:
        audit = Replay(root, folder, split, labels, checks)
        for (q, entries), (b, ids) in zip(samples, original, strict=True):
            if q != b.number:
                raise ValueError("Wrong writing position")
            audit.compare(b, ids, entries)
            checked += 1
    if checks or checked != len(jobs):
        raise ValueError("Missing checks")
    print(
        split,
        "cuts",
        checked,
        "positions",
        audit.n_slots,
        "offers",
        audit.n_pairs,
        "labels",
        audit.n_links,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
