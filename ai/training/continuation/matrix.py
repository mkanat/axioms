"""Predict a right boundary and use it as an origin for further alignments."""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from statistics import median_low
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

type Row = tuple[str, ...]
END = ""  # Whitespace splitting cannot produce an empty token.


def _winners(counts: Counter[str]) -> Row:
    high = max(counts.values())
    return tuple(sorted(word for word, n in counts.items() if n == high))


def _order(counts: Counter[str]) -> Row:
    return tuple(sorted(counts, key=lambda word: (-counts[word], word)))


def _popular(endings: Iterable[Row]) -> Row:
    counts = Counter(endings)
    return min(counts, key=lambda row: (-counts[row], row))


def _shortest(pool: list[tuple[int, Row]]) -> tuple[int, list[Row]]:
    """Pick a common final Mass, then its closest observed End position."""
    terminal = _winners(Counter(row[-1] for _, row in pool))[0]
    distance = min(d for d, row in pool if row[-1] == terminal)
    return distance, [row for d, row in pool if d == distance and row[-1] == terminal]


def _admit(tiers: list[Counter[str]], required: int, fallback: Row) -> Row:
    """Start in the best occupied tier. Loosen only to corroborate a choice."""
    counts: Counter[str] = Counter()
    for tier in reversed(tiers):
        counts.update(tier)
        if max(counts.values(), default=0) >= required:
            return _winners(counts)
    # Admitting the zero-match tier restores the whole +1 column.
    return fallback


def _following(row: Row, remaining: int) -> str:
    return row[-remaining] if remaining else END


def _matches(prefix: Row, row: Row, remaining: int) -> int:
    """Count matching Masses at the same signed offsets before an origin."""
    matches = 0
    for i in range(2, min(len(prefix), len(row) - remaining) + 1):
        if prefix[-i] == row[-remaining - i]:
            matches += 1
    return matches


class Matrix:
    """Keep row witnesses to distinguish joint observations from separate cells."""

    def __init__(self, rows: Iterable[Row]) -> None:
        """Index each observed Mass by how far it lies from End."""
        self.lengths: list[int] = []
        self.positions: dict[str, dict[int, list[Row]]] = defaultdict(
            lambda: defaultdict[(int, list[Row])](list)
        )
        self._occurrences: dict[str, list[tuple[int, Row]]] = defaultdict(list)
        self.after: dict[str, Counter[str]] = defaultdict(Counter)
        for row in rows:
            self.lengths.append(len(row))
            for d, word in enumerate(reversed(row)):
                # M(word, End) contains -(d+1). The +1 column includes End.
                self.positions[word][d].append(row)
                self._occurrences[word].append((d, row))
                self.after[word][_following(row, d)] += 1
        self.order = {word: _order(counts) for word, counts in self.after.items()}
        self._neighbors: dict[str, set[tuple[int, str]]] = {}
        self._columns: dict[tuple[str, int], dict[str, list[int]]] = {}
        self._median = {
            word: median_low(d for d, _ in pool)
            for word, pool in self._occurrences.items()
        }
        self._remaining: dict[tuple[str, str], Counter[int]] = {}
        self._successors: dict[tuple[str, int, str | None], str] = {}

    def _column(self, origin: str, offset: int, earlier: str) -> list[int]:
        """Look up matching occurrence IDs, indexing each requested column once."""
        key = origin, offset
        if key not in self._columns:
            index: dict[str, list[int]] = defaultdict(list)
            for i, (d, row) in enumerate(self._occurrences[origin]):
                if d + offset < len(row):
                    index[row[-d - offset - 1]].append(i)
            self._columns[key] = index
        return self._columns[key].get(earlier, [])

    def _cells(self, word: str) -> set[tuple[int, str]]:
        """Occupied adjacent columns, with the sign distinguishing Start and End."""
        if word not in self._neighbors:
            cells: set[tuple[int, str]] = set()
            for d, rows in self.positions.get(word, {}).items():
                for row in rows:
                    left = row[-d - 2] if len(row) > d + 1 else ""
                    cells.add((-1, left))
                    cells.add((1, _following(row, d)))
            self._neighbors[word] = cells
        return self._neighbors[word]

    def _overlap(self, x: str, y: str) -> Fraction:
        left, right = self._cells(x), self._cells(y)
        common = len(left & right)
        return Fraction(common, len(left) + len(right) - common)

    def short(self, prefix: Row) -> dict[str, Row]:
        """Choose brief, observed endings, with and without Mobility alignment."""
        if not prefix or prefix[-1] not in self.positions:
            return {}
        # Take the longest repeated Collection anchored on the last Mass.
        last = prefix[-1]
        pool = self._occurrences[last]
        ids: set[int] = set()
        size = 1
        for offset, word in enumerate(reversed(prefix[:-1]), 1):
            matches = self._column(last, offset, word)
            found = ids.intersection(matches) if ids else set(matches)
            if len(found) < 2:
                break
            ids = found
            size += 1
        if ids:
            pool = [pool[i] for i in ids]
        distance, rows = _shortest(pool)
        if not distance:
            return {"brief": (), "mobile": ()}
        brief = _popular(row[-distance:] for row in rows)
        # Among the remaining witnesses compare the nearest unaligned origin
        # first, then the next. Missing observations supply no agreement.
        for i in range(size + 1, len(prefix) + 1):
            scored = [
                self._overlap(prefix[-i], row[-distance - i])
                if distance + i <= len(row)
                else Fraction()
                for row in rows
            ]
            high = max(scored)
            rows = [row for row, s in zip(rows, scored, strict=True) if s == high]
        return {"brief": brief, "mobile": _popular(row[-distance:] for row in rows)}

    def start(self, prefix: Row) -> dict[str, Row]:
        """Compare the best aligned rows with and without a fixed Start."""
        if not prefix:
            return {}
        pool = self._occurrences.get(prefix[-1], [])
        fixed = [(d, row) for d, row in pool if len(row) == len(prefix) + d]
        if not fixed:
            return {}

        def retrieve(source: list[tuple[int, Row]]) -> Row:
            tiers: dict[int, list[tuple[int, Row]]] = defaultdict(list)
            for d, row in source:
                tiers[_matches(prefix, row, d)].append((d, row))
            distance, rows = _shortest(tiers[max(tiers)])
            return _popular(row[-distance:] for row in rows) if distance else ()

        result = retrieve(fixed)
        first = result[0] if result else END
        return {
            "anywhere": retrieve(pool),
            "start": result,
            "start_pair": self.bounded(prefix, first, len(result))["pair"],
        }

    def choices(self, prefix: Row) -> dict[str, Row]:
        """Return all tied next Masses under each alignment rule."""
        if not prefix or prefix[-1] not in self.positions:
            return {}
        last = prefix[-1]
        witnesses = self._occurrences[last]
        counts: Counter[int] = Counter()
        adjacent: Counter[str] = Counter()
        for offset, earlier in enumerate(reversed(prefix[:-1]), 1):
            matches = self._column(last, offset, earlier)
            counts.update(matches)
            if offset == 1:
                for i in matches:
                    d, row = witnesses[i]
                    adjacent[_following(row, d)] += 1
        tiers: list[Counter[str]] = [Counter() for _ in prefix]
        for i, count in counts.items():
            d, row = witnesses[i]
            tiers[count][_following(row, d)] += 1
        fallback = _winners(self.after[last])
        return {
            "last": fallback,
            "nearest": _admit([adjacent], 2, fallback),
            "best": _admit(tiers, 1, fallback),
            "repeated": _admit(tiers, 2, fallback),
        }

    def distances(self, prefix: Row, first: str) -> dict[str, int]:
        """Count remaining surface positions, including the first predicted one."""
        last = prefix[-1]
        key = last, first
        if key not in self._remaining:
            self._remaining[key] = Counter(
                d for d, row in self._occurrences[last] if _following(row, d) == first
            )
        counts = self._remaining[key]
        support = {
            d: sum(
                d + i in self.positions.get(word, {})
                for i, word in enumerate(reversed(prefix))
            )
            for d in counts
        }
        high = max(support.values())
        return {
            "last": self._median[last],
            "last+first": median_low(counts.elements()),
            "origins": median_low(d for d in counts.elements() if support[d] == high),
        }

    def free(self, first: str) -> Row | None:
        """Re-align on each generated Mass alone. A repeat proves a cycle."""
        output: list[str] = []
        word = first
        while word != END:
            if word in output:
                return None
            output.append(word)
            word = self.order[word][0]
        return tuple(output)

    def _successor(self, word: str, d: int, previous: str | None = None) -> str:
        """Require one row to witness all selected origins simultaneously."""
        key = word, d, previous
        if key not in self._successors:
            counts = Counter(
                row[-d]
                for row in self.positions[word][d]
                if previous is None or (len(row) > d + 1 and row[-d - 2] == previous)
            )
            self._successors[key] = _winners(counts)[0]
        return self._successors[key]

    def bounded(self, prefix: Row, first: str, distance: int) -> dict[str, Row]:
        """Walk toward a predicted End, retaining different origins each time."""
        if not distance:
            return dict.fromkeys(("separate", "shared", "pair", "replay"), ())
        last = prefix[-1]
        rows = self.positions[last][distance]
        witness = max(
            (row for row in rows if row[-distance] == first),
            key=lambda row: _matches(prefix, row, distance),
        )
        separate = [first]
        shared = [first]
        pair = [last, first]
        for d in range(distance - 1, 0, -1):
            # A +1 witness and an End-offset witness may be different rows.
            successor = next(
                word
                for word in self.order[separate[-1]]
                if word != END and d - 1 in self.positions[word]
            )
            separate.append(successor)

            shared.append(self._successor(shared[-1], d))
            pair.append(self._successor(pair[-1], d, pair[-2]))

        return {
            "separate": tuple(separate),
            "shared": tuple(shared),
            "pair": tuple(pair[1:]),
            "replay": witness[-distance:],
        }

    def seen_ending(self, suffix: Row) -> bool:
        """Test exact occurrence through End, regardless of the preceding Mass."""
        if not suffix:
            return True
        rows = self.positions.get(suffix[0], {}).get(len(suffix) - 1, [])
        return any(row[-len(suffix) :] == suffix for row in rows)

    def seen_span(self, words: Row) -> bool:
        """Look anywhere in a training sentence, including away from End."""
        if not words:
            return True
        return any(
            row[len(row) - d - len(words) : len(row) - d] == words
            for d, row in self._occurrences.get(words[-1], [])
            if len(row) >= d + len(words)
        )
