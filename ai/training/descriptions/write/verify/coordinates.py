"""Compare restoration of a whole description with restoration of its positions."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.write.verify.full import Reader, evidence, records
from ai.training.descriptions.write.verify.load import DATA, ROOT, Pairs, numbers
from ai.training.descriptions.write.verify.positions import (
    Boundaries,
    Move,
    choose,
    transplant,
)
from ai.training.descriptions.write.verify.raw import Spelling
from ai.training.descriptions.write.verify.votes import winner

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from ai.training.descriptions.write.verify.load import Request
    from ai.training.descriptions.write.verify.positions import Words


class Return(NamedTuple):
    """Keep the two lists of movements even when the resulting words agree."""

    changed: Words
    expected: list[Move]
    selected: list[Move]
    restored: bool

    def exact(self) -> bool:
        """Require the original pair of positions for every selected interval."""
        return self.expected == self.selected

    def blocked(self) -> bool:
        """At least one expected exchange was displaced by a competing one."""
        return not set(self.expected).issubset(self.selected)

    def check_single(self) -> None:
        """Check that a successful single change switches origins only on a crossed tie."""
        if not self.restored or (len(self.expected) != 1 and len(self.selected) != 1):
            return
        if len(self.expected) != len(self.selected):
            raise ValueError("A successful single exchange split on return")
        intended, chosen = self.expected[0], self.selected[0]
        if intended == chosen:
            return
        if intended.rank()[:5] != chosen.rank()[:5]:
            raise ValueError("Different flanks, widths or offset on single return")
        if not (intended.x < chosen.x and intended.y > chosen.y):
            raise ValueError("A successful change of origin did not cross positions")

    def conflicts(self) -> Iterator[str]:
        """Locate the first competitor to claim each missing inverse's positions."""
        for move in self.expected:
            if move in self.selected:
                continue
            earlier = [
                other
                for other in self.selected
                if other.rank() < move.rank() and overlap(other, move)
            ]
            if not earlier:
                raise ValueError("Missing inverse without an earlier conflict")
            rank = min(other.rank() for other in earlier)
            if rank[:2] < move.rank()[:2]:
                yield "flanks"
            elif rank[2:4] < move.rank()[2:4]:
                yield "widths"
            else:
                yield "positions"


def overlap(a: Move, b: Move) -> bool:
    """Test intersection in each of the three rows."""
    return (
        max(a.x, b.x) < min(a.x + a.w, b.x + b.w)
        or max(a.y, b.y) < min(a.y + a.v, b.y + b.v)
        or max(a.d, b.d) < min(a.d + a.v, b.d + b.v)
    )


def inverse(steps: list[Move]) -> list[Move]:
    """Translate every original description offset through the earlier changes."""
    out = []
    shift = 0
    for s in steps:
        out.append(Move(s.y, s.x, s.d + shift, s.v, s.w, s.left, s.right))
        shift += s.w - s.v
    return out


def measure(visible: Words, old: Words, short: Words, steps: list[Move]) -> Return:
    """Check availability of the physical inverses before resolving overlaps."""
    changed = transplant(visible, short, steps)
    predicted = inverse(steps)
    offered = sorted(Boundaries(old).intervals(visible, changed), key=Move.rank)
    if any(s not in offered for s in predicted):
        raise ValueError("A required inverse is unavailable")
    if transplant(old, changed, predicted) != short:
        raise ValueError("The computed inverse does not restore the description")
    chosen = choose(offered)
    result = Return(
        changed, predicted, chosen, transplant(old, changed, chosen) == short
    )
    if result.exact() and not result.restored:
        raise ValueError("Inverted moves did not restore the words")
    if result.restored and not result.exact() and not result.blocked():
        raise ValueError("An additional, disjoint exchange left every word unchanged")
    result.check_single()
    return result


FIELDS = (
    "changed",
    "placements",
    "exact",
    "only_words",
    "different_extent",
    "blocked_failure",
    "extra_failure",
    "flanks",
    "widths",
    "positions",
)
GROUPS = ("retained", "maximum")
KINDS = ("any", "multiple", "unequal")
LABELS = ("shared", "repeated", "reciprocal", "coordinates")


class Counts:
    """Separate all recorded supporters from those voting at maximum width."""

    def __init__(self) -> None:
        """Record counts also for overlapping groups of more difficult exchanges."""
        self.totals: Counter[str] = Counter()
        self.rows: dict[tuple[str, str], Counter[str]] = {
            (g, k): Counter() for g in GROUPS for k in KINDS
        }

    def note(self, outcome: Return, *, maximum: bool) -> None:
        """Classify each nonempty change once in every applicable group."""
        metrics = Counter(changed=1, placements=len(outcome.expected))
        if outcome.exact():
            metrics["exact"] += 1
        elif outcome.restored:
            metrics["only_words"] += 1
            expected = [m[2:5] for m in outcome.expected]
            actual = [m[2:5] for m in outcome.selected]
            metrics["different_extent"] += expected != actual
        elif outcome.blocked():
            metrics["blocked_failure"] += 1
        else:
            metrics["extra_failure"] += 1
        if not outcome.exact():
            metrics.update(outcome.conflicts())
        affected = ["any"]
        if len(outcome.expected) > 1:
            affected.append("multiple")
        if any(s.v != s.w for s in outcome.expected):
            affected.append("unequal")
        for group in GROUPS if maximum else GROUPS[:1]:
            for kind in affected:
                self.rows[(group, kind)].update(metrics)

    def lines(self) -> Iterator[str]:
        """Print a table with disjoint return types and explicit denominators."""
        for name, count in sorted(self.totals.items()):
            yield f"{name} {count}"
        yield "\t".join(("group", "changes", *FIELDS))
        for (group, kind), stats in self.rows.items():
            yield "\t".join((group, kind, *(str(stats[key]) for key in FIELDS)))


def decisions(
    visible: Words, pairs: Pairs, supports: list[Words], report: Counts
) -> tuple[Words, ...]:
    """Rebuild the three published votes alongside the stricter whole reply."""
    report.totals["paragraphs"] += 1
    report.totals["retained"] += len(supports)
    if not supports:
        report.totals["literal"] += 1
        most = max(range(len(pairs.frequency)), key=pairs.frequency.__getitem__)
        return (pairs.names.row(most),) * len(LABELS)
    votes: list[list[Words]] = [[] for _ in LABELS]
    changed, different = False, False
    for row in supports:
        page, restored = row[0], row[5]
        maximum = row[3] == supports[0][3]
        if row[6]:
            short = pairs.names.row(page)
            steps = [Move(*row[j : j + 7]) for j in range(7, len(row), 7)]
            if len(steps) != row[6]:
                raise ValueError("Missing placement")
            result = measure(visible, pairs.prose.row(page), short, steps)
            if restored != result.restored:
                raise ValueError("Inconsistent return flag")
            report.note(result, maximum=maximum)
            if not maximum:
                continue
            changed = True
            different |= result.restored and not result.exact()
            moved = result.changed
            strict = moved if result.exact() else short
        elif maximum and restored == 1:
            short = moved = strict = pairs.names.row(page)
        elif not maximum and restored == 1:
            continue
        else:
            raise ValueError("Unexpected flag on unchanged supporter")
        votes[0].append(short)
        votes[1].append(moved)
        votes[2].append(moved if restored else short)
        votes[3].append(strict)
    report.totals["maximum"] += len(votes[0])
    report.totals["pages_with_movement"] += changed
    report.totals["pages_with_word_only_return"] += different
    chosen = tuple(map(winner, votes))
    for j, label in enumerate(LABELS[:3]):
        report.totals[f"coordinates_differs_{label}"] += chosen[3] != chosen[j]
    return chosen


def decoder(index: Path, ids: dict[str, int]) -> Callable[[int], str]:
    """Look up unobserved words only in the supplied paragraph vocabulary."""
    terms = Spelling(index)
    n = len(terms.starts) - 1
    other = {i: word for word, i in ids.items() if i >= n}

    @lru_cache(maxsize=65536)
    def spelling(word: int) -> str:
        if word >= n:
            return other[word]
        return terms.data[terms.starts[word] : terms.starts[word + 1] - 1].decode()

    return spelling


def run(base: Path, queries: Path, split: str, destination: Path) -> Counts:
    """Write the additional comparison before opening any prior reply ledger."""

    def paragraphs() -> Iterator[Request]:
        for _, q in records(queries / f"{split}.blank.tsv", "blank", [], None):
            yield q

    index = base / "index"
    pairs = Pairs(index)
    ids = numbers(index, paragraphs())
    spelling = decoder(index, ids)
    report = Counts()
    sources = Reader(evidence(base / f"{split}.evidence.tsv"))
    checks = {label: hashlib.sha256() for label in LABELS}
    with destination.open("wb") as out:
        for i, q in enumerate(paragraphs()):
            if q.page != i:
                raise ValueError("Out of order paragraph")
            visible = tuple(map(ids.__getitem__, q.tokens))
            try:
                answers = decisions(visible, pairs, sources.take(i), report)
            except ValueError as error:
                error.add_note(f"article ordinal {i}")
                raise
            for label, answer in zip(LABELS, answers, strict=True):
                line = f"{i}\t0\tend\t{' '.join(map(spelling, answer))}\n".encode()
                checks[label].update(line)
                if label == "coordinates":
                    out.write(line)
    if sources.next:
        raise ValueError("Unexpected extra supporters")
    for label in LABELS:
        path = (
            base / f"{split}.{label}.blank.tsv"
            if label != "coordinates"
            else destination
        )
        with path.open("rb") as f:
            if checks[label].digest() != hashlib.file_digest(f, "sha256").digest():
                raise ValueError("Different complete blank ledger", label)
    return report


def main() -> None:
    """Publish decisions and digests after the original ledgers agree."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot uses development rows only")
    base = ROOT / "pilot" if args.pilot else ROOT
    queries = DATA / "checks" / ("pilot" if args.pilot else "")
    folder = ROOT / "verify" / ("pilot" if args.pilot else "")
    folder.mkdir(parents=True, exist_ok=True)
    final = folder / f"{args.split}.coordinates.blank.tsv"
    with TemporaryDirectory(dir=folder) as t:
        path = Path(t) / final.name
        report = run(base, queries, args.split, path)
        path.replace(final)
    print("\n".join(report.lines()))
    with final.open("rb") as saved:
        digest = hashlib.file_digest(saved, "sha256").hexdigest()
    seal = f"{digest}  {final}\n"
    final.with_suffix(".sha256").write_text(seal, encoding="ascii")
    print(seal, end="")


if __name__ == "__main__":
    main()
