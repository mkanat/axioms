"""Independently recover paired placements from each possible interval in a row."""

from __future__ import annotations

import argparse
import struct
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.descriptions.meaning.prepare import WORK

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

HIT = struct.Struct("<9I")
PICK = struct.Struct("<10I")
STATS = struct.Struct("<12I")
EXPOSURE = struct.Struct("<3I")
SIZES = struct.Struct("<2I")
type Phrase = tuple[int, ...]
type Marks = Counter[tuple[int, ...]]


def words(k: Phrase) -> Phrase:
    """Ignore unoccupied positions to the right of a recorded interval."""
    return tuple(t for t in k if t)


def packed(k: Phrase) -> Phrase:
    """Represent the first one through three positions."""
    return k + (0,) * (3 - len(k))


def picks(path: Path) -> dict[tuple[Phrase, Phrase], Phrase]:
    """Use complete collections as keys, with no padding."""
    return {
        (words(r[:3]), words(r[3:6])): r[6:]
        for r in PICK.iter_unpack(path.read_bytes())
    }


def load(root: Path, step: str) -> dict[Phrase, list[Phrase]]:
    """Recover the list of eligible altered origins for each later round."""
    available = picks(root / (step + ".fraction"))
    if step == "B":
        for earlier in ("A", "AB"):
            for key in picks(root / (earlier + ".fraction")):
                available.pop(key, None)
    forward: dict[Phrase, list[Phrase]] = defaultdict(list)
    for x, y in available:
        forward[y].append(x)
    return forward


@dataclass(frozen=True, slots=True)
class Span:
    """Hold the two ends and all written symbols."""

    start: int
    stop: int
    value: Phrase

    def offset(self, origin: Span) -> int:
        """Find the displacement between the two nearest positions."""
        if self.stop <= origin.start:
            return self.stop - 1 - origin.start
        if self.start >= origin.stop:
            return self.start - origin.stop + 1
        return 0


def spans(row: Phrase) -> Iterator[Span]:
    """List the possible intervals before asking about any common words."""
    for start in range(len(row)):
        for stop in range(start + 1, min(len(row), start + 3) + 1):
            yield Span(start, stop, row[start:stop])


def unique(row: Phrase) -> dict[Phrase, Span]:
    """Keep each string only if it has just one placement."""
    table: dict[Phrase, Span] = {}
    repeated = set()
    for part in spans(row):
        if part.value in table:
            repeated.add(part.value)
        table[part.value] = part
    return {k: v for k, v in table.items() if k not in repeated}


def opportunities(row: Phrase, opposite: Phrase, letters: bytes) -> list[Span]:
    """Set aside spellings present in both rows, even away from an anchor."""
    blocked = set(opposite)
    return [
        part
        for part in spans(row)
        if not blocked.intersection(part.value)
        and all(letters[i] for i in part.value)
        and sum(letters[i] for i in part.value) >= 2
    ]


def examine(
    ordinal: int,
    paragraph: Phrase,
    description: Phrase,
    letters: bytes,
    rules: list[dict[Phrase, list[Phrase]]],
) -> Iterator[tuple[int, Phrase]]:
    """Try every eligible pair of intervals at every unambiguous origin."""
    if not 0 < len(paragraph) <= 2048 or not 0 < len(description) <= 64:
        return
    order = ordinal % 5
    xp, yp = unique(paragraph), unique(description)
    a = opportunities(paragraph, description, letters)
    b = opportunities(description, paragraph, letters)
    for y, yr in yp.items():
        for phase, book in enumerate(rules, 1):
            if phase == 1:
                if len(y) != 1 or letters[y[0]] < 2:
                    continue
                sources = [y]
            elif order < phase or order == 4:
                continue
            else:
                sources = book.get(y, [])
            for x in sources:
                if x not in xp:
                    continue
                for row in mark(ordinal, a, b, xp[x], yr):
                    yield phase, row


def mark(
    ordinal: int, a: list[Span], b: list[Span], source: Span, target: Span
) -> Iterator[Phrase]:
    """Recover all signed distances from a specified origin."""
    for v in b:
        dy = v.offset(target)
        if abs(dy) != 1:
            continue
        for u in a:
            dx = u.offset(source)
            if 1 <= abs(dx) <= 4:
                shape = (-dx - 1 if dx < 0 else dx + 3) + (8 if dy > 0 else 0)
                yield (
                    *packed(u.value),
                    *packed(v.value),
                    ordinal,
                    target.value[0],
                    shape,
                )


def samples(
    root: Path, every: int, *, reserve: bool
) -> Iterator[tuple[int, Phrase, Phrase]]:
    """Choose ordinal samples independently of which openings led to a proposal."""
    with (root / "rows").open("rb") as f:
        i = 0
        while pair := f.read(SIZES.size):
            left, right = SIZES.unpack(pair)
            n = left + right
            if i % every == 0 and (i % 5 == 4) == reserve:
                r = struct.unpack(f"<{n}I", f.read(n * 4))
                yield i, r[:left], r[left:]
            else:
                f.seek(n * 4, 1)
            i += 1


def stream(path: Path, record: struct.Struct) -> Iterator[Phrase]:
    """Read a complete binary file in small blocks."""
    with path.open("rb") as f:
        while b := f.read(record.size * 65536):
            yield from record.iter_unpack(b)


def replay(root: Path, every: int, *, reserve: bool = False) -> None:
    """Compare the full multiplicity of every recovered interval pair."""
    if every < 1 or every % 5 == 0:
        raise ValueError("Choose a positive interval coprime to five")
    letters = (root / "letters").read_bytes()
    rules: list[dict[Phrase, list[Phrase]]] = [{}]
    if not reserve:
        rules.extend([load(root, "A"), load(root, "B")])
    count = 0
    generated: list[Marks] = [Counter() for _ in rules]
    for i, x, y in samples(root, every, reserve=reserve):
        count += 1
        for phase, row in examine(i, x, y, letters, rules):
            generated[phase - 1][row] += 1
    for phase, results in enumerate(generated, 1):
        actual: Marks = Counter()
        stage = 4 if reserve else phase
        for k in range(64):
            actual.update(
                r for r in stream(root / f"hits{stage}.{k}", HIT) if r[6] % every == 0
            )
        if actual != results:
            raise ValueError(
                (
                    stage,
                    (actual - results).most_common(2),
                    (results - actual).most_common(2),
                )
            )
        print(count, "rows, pass", stage, "matched", results.total(), "placements")


def main() -> None:
    """Use all rehearsal pages or every 509th page in the full experiment."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=("dev", "train"))
    parser.add_argument("--reserve", action="store_true")
    a = parser.parse_args()
    replay(WORK / a.source, 1 if a.source == "dev" else 509, reserve=a.reserve)


if __name__ == "__main__":
    main()
