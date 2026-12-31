"""Test whether reversing a Collection helps distinguish opposite Meanings."""

from __future__ import annotations

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

HERE = Path(__file__).parent
DATA = Path("tmp/symbols")
type Quartet = tuple[str, str, str, str]
type Pair = tuple[str, str]
type Triple = tuple[str, str, str]


def probes() -> dict[str, list[Quartet]]:
    """Acquire evaluation questions written independently of the training text."""
    groups: dict[str, list[Quartet]] = defaultdict(list)
    for line in (HERE.parent / "meaning/probes.txt").read_text().splitlines():
        if line:
            kind, a, b, c, d = line.split()
            groups[kind].append((a, b, c, d))
    for line in (HERE / "replication.txt").read_text().splitlines():
        a, b, c, d = line.split()
        groups["replication"].append((a, b, c, d))
    return groups


def distinct_rows_option() -> bool:
    """Parse the shared control for repeated observations."""
    parser = ArgumentParser()
    parser.add_argument(
        "--distinct-rows",
        action="store_true",
        help="Count an identical training row once.",
    )
    return bool(parser.parse_args().distinct_rows)


def rows(
    corpora: Iterable[str], *, distinct: bool = False, by_parity: bool = False
) -> Iterator[tuple[str, list[str]]]:
    """Yield document identity and the case-folded Masses of each row."""
    seen: set[tuple[int, bytes]] = set()
    for corpus in corpora:
        directory = DATA / corpus
        with (
            (directory / "train.txt").open(encoding="utf-8") as lines,
            (directory / "train.ids").open(encoding="utf-8") as ids,
        ):
            for row, doc in zip(lines, ids, strict=True):
                folded = row.casefold()
                if distinct:
                    # Keep construction and evaluation halves independent.
                    half = int(doc.removeprefix("train")) % 2 if by_parity else 0
                    key = half, sha256(folded.encode()).digest()
                    if key in seen:
                        continue
                    seen.add(key)
                yield doc.strip(), folded.split()


@dataclass
class Evidence:
    """Keep only the rows and cells needed for queries about the specified Masses."""

    frames: dict[str, set[Pair]] = field(default_factory=lambda: defaultdict(set))
    middle: dict[Pair, dict[str, set[str]]] = field(
        default_factory=lambda: defaultdict(dict)
    )

    def observe(self, doc: str, row: list[str], focus: set[str]) -> None:
        """Record same-row flanks and ordered triples. The empty Mass marks an edge."""
        if focus.isdisjoint(row):
            return
        for i, x in enumerate(row):
            if x not in focus:
                continue
            left = row[i - 1] if i else ""
            right = row[i + 1] if i + 1 < len(row) else ""
            self.frames[x].add((left, right))
            if i + 2 < len(row) and (y := row[i + 2]) in focus and right.isalpha():
                self.middle[(x, y)].setdefault(right, set()).add(doc)

    def overlap(self, x: str, y: str) -> Fraction:
        """Compare the flanks of two Masses, counting a given pair only once."""
        f, g = self.frames.get(x, set()), self.frames.get(y, set())
        return Fraction(len(f & g), len(f) + len(g) or 1)

    def ranks(self, x: str, y: str) -> dict[str, tuple[int, Fraction]]:
        """Rank potential substitutes by shared positions, with and without reversal."""
        overlap = self.overlap(x, y)
        m, n = self.middle.get((x, y), {}), self.middle.get((y, x), {})
        seen = m.keys() | n.keys()
        reverse = m.keys() & n.keys()
        repeated = {k for k in seen if len(m.get(k, set()) | n.get(k, set())) > 1}
        return {
            "flanks": (0, overlap),
            "reversal only": (-len(reverse), Fraction()),
            "any": (-len(seen), overlap),
            "repeated": (-len(repeated), overlap),
            "independent": (-len(reverse & repeated), overlap),
            "reversal": (-len(reverse), overlap),
        }


def outcomes(evidence: Evidence, q: Quartet) -> dict[str, list[int]]:
    """Give each possible reference a same-pole partner and each of two foils."""
    complete = all(w in evidence.frames for w in q)
    result: dict[str, list[int]] = defaultdict(list)
    # a/b and c/d are partners. Each faces its aligned and crossed foils.
    for i, x in enumerate(q):
        partner = evidence.ranks(x, q[i ^ 1])
        for foil in (i ^ 2, i ^ 3):
            other = evidence.ranks(x, q[foil])
            for key, p in partner.items():
                r = other[key]
                result[key].append((p > r) - (p < r) if complete else 0)
    return result


def report(evidence: Evidence, name: str, questions: list[Quartet]) -> None:
    """Keep tied decisions and compare methods on whole quartets as well."""
    scores = [outcomes(evidence, q) for q in questions]
    missing = sum(any(w not in evidence.frames for w in q) for q in questions)
    print(name, len(scores), "quartets,", missing, "incomplete")
    for key in scores[0]:
        results = [v for s in scores for v in s[key]]
        d = Counter(results)
        gains = [sum(s[key]) - sum(s["flanks"]) for s in scores]
        print(
            f"{key:15s} {d[1]:3d}/{d[-1]:3d}/{d[0]:3d}",
            f"{50 + 50 * sum(results) / len(results):5.1f}%",
            "direct/cross",
            *(
                f"{50 + 100 * sum(results[i::2]) / len(results):5.1f}%"
                for i in range(2)
            ),
            "quartets improved/worse",
            sum(i > 0 for i in gains),
            sum(i < 0 for i in gains),
        )


def run(*, distinct: bool = False) -> None:
    """Use training rows only and an unordered list of queried Masses for indexing."""
    groups = probes()
    focus = {w for questions in groups.values() for q in questions for w in q}
    for corpora in [("brown", "books"), ("wiki",)]:
        print(*corpora, "wins/losses/ties")
        evidence = Evidence()
        for doc, row in rows(corpora, distinct=distinct):
            evidence.observe(doc, row, focus)
        for name, questions in groups.items():
            report(evidence, name, questions)


if __name__ == "__main__":
    run(distinct=distinct_rows_option())
