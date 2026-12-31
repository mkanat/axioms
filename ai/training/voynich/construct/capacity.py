"""Count complete constructions under M, without a ranking or substitution path."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.example.run import observe
from ai.training.voynich.grammar import pieces

from .data import END, PANELS, SOURCE, START, divide, lines, windows
from .score import RESULTS, save

if TYPE_CHECKING:
    from .data import Line, Rows
    from .score import Values


class Language:
    """A bit for each Mass. The future slots know what all past origins permit."""

    def __init__(self, training: Rows) -> None:
        """Use the original M, ignoring d=0 and redundant negative distances."""
        counts = Counter(w for row in training for w in row)
        self.code = {w: i for i, (w, _) in enumerate(counts.most_common())}
        self.code[START] = -1
        self.code[END] = -2
        self.lengths = set(map(len, training))
        self.bits: dict[int, list[int]] = {
            x: [0] * (max(self.lengths) + 2) for x in self.code.values()
        }
        self.before_end = [0] * (max(self.lengths) + 2)
        for (a, b), positions in observe(
            " ".join((START, *r, END)) for r in training
        ).items():
            x = self.code[b]
            y = self.code[a]
            for d in positions:
                if d > 0 and y >= 0:
                    self.bits[x][d] |= 1 << y
                elif d > 0 and a == END and x >= 0:
                    self.before_end[d] |= 1 << x
        self.triples: dict[tuple[int, int], int] = defaultdict(int)
        for row in training:
            for a, b, c in windows((START, *row), 3):
                self.triples[(self.code[a], self.code[b])] |= 1 << self.code[c]
        self.closing = {
            (self.code[r[-2] if len(r) > 1 else START], self.code[r[-1]])
            for r in training
        }

    def initial(self, n: int) -> tuple[int, ...]:
        """Exact positions from both boundaries."""
        return tuple(
            self.bits[-1][i] & self.before_end[n + 1 - i] for i in range(1, n + 1)
        )

    def accepts(self, row: Line, *, local: bool) -> bool:
        """Verify positions in a supplied row directly."""
        if len(row) not in self.lengths or any(w not in self.code for w in row):
            return False
        ids = tuple(self.code[w] for w in row)
        if any(
            1 << x & mask == 0
            for x, mask in zip(ids, self.initial(len(row)), strict=True)
        ):
            return False
        if local and (
            ((-1, *ids)[-2], ids[-1]) not in self.closing
            or any(
                not self.triples.get((a, b), 0) & (1 << c)
                for a, b, c in zip((-1, *ids), ids, ids[1:], strict=False)
            )
        ):
            return False
        return all(
            self.bits[x][d] & (1 << y)
            for i, x in enumerate(ids)
            for d, y in enumerate(ids[i + 1 :], 1)
        )

    def count(self, n: int, *, local: bool) -> int:
        """Branch on each legal occupant, intersect the remaining signed columns."""
        if n not in self.lengths:
            return 0

        @lru_cache(maxsize=50000)
        def suffix(masks: tuple[int, ...], left: int, last: int) -> int:
            possible = masks[0]
            if local and last != -1:
                possible &= self.triples.get((left, last), 0)
            if len(masks) == 1 and not local:
                return possible.bit_count()
            total = 0
            while possible:
                bit = possible & -possible
                possible -= bit
                x = bit.bit_length() - 1
                if len(masks) == 1:
                    total += int((last, x) in self.closing)
                    continue
                columns = self.bits[x]
                remaining = tuple(m & columns[d] for d, m in enumerate(masks[1:], 1))
                if all(remaining):
                    total += suffix(
                        remaining, last if local else -1, x if local else -1
                    )
            return total

        size = suffix(self.initial(n), -1, -1)
        suffix.cache_clear()
        return size


def measure(train: Rows, test: Rows, level: str) -> list[Values]:
    """Count exact support among all new types, at each length."""
    data = Language(train)
    observed = set(train)
    hidden = set(test) - observed
    results: list[Values] = []
    for n in sorted(set(map(len, observed | hidden))):
        if level == "line" and n < 3:
            continue
        targets = [r for r in hidden if len(r) == n]
        known = sum(len(r) == n for r in observed)
        for local in (False, True):
            hits = sum(data.accepts(t, local=local) for t in targets)
            total = data.count(n, local=local)
            if total < known + hits:
                raise ValueError("Underestimated the space of possible rows")
            results.append(
                (level, n, int(local), known, len(targets), hits, total, total - known)
            )
    return results


def evaluate(job: tuple[Path, str]) -> list[Values]:
    """Use the same definition at both levels, keeping extended EVA units intact."""
    source, panel = job
    a, b = divide(source, panel)
    train, test = lines(a), lines(b)

    def words(rows: Rows) -> Rows:
        return sorted({pieces(w) for r in rows for w in r})

    output = measure(train, test, "line") + measure(words(train), words(test), "word")
    return [(panel, *r) for r in output]


def main() -> None:
    """Count layouts with the two boundaries, with and without local Collections."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        groups = list(pool.map(evaluate, [(args.source, p) for p in PANELS]))
    save(
        args.out / "capacity.tsv",
        "panel level length local known targets hits total new",
        (r for g in groups for r in g),
    )


if __name__ == "__main__":
    main()
