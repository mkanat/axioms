"""Reconstruct the signed vote and form exposure directly from the three rows."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.checks.ledger import methods, output, sealed, visible
from ai.training.inquiries.checks.source import ROOT, fold, positions

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.inquiries.checks.source import Words


type Example = tuple[Words, Words, Words]
type Columns = Counter[tuple[int, int]]
type Boundary = list[list[int]]


def mass(s: str) -> int:
    """Code only Equality of form. Leave letters distinct from decimal widths."""
    if s.isdecimal():
        return min(6, len(s))
    if s[0].isupper():
        return 7
    return 8 if s[0].islower() else 9


def shapes(p: Words) -> bytes:
    """Include two distinct edge symbols."""
    return bytes([0, *map(mass, p), 255])


def heads(q: Words) -> Iterator[Words]:
    """Give longer openings precedence when supported by enough demonstrations."""
    for width in range(min(2, len(q)), -1, -1):
        yield q[:width]


@dataclass(slots=True)
class Evidence:
    """All observations for one leading Collection in the question."""

    cells: Columns = field(default_factory=Counter)
    alone: Counter[bytes] = field(default_factory=Counter)
    flanked: Counter[bytes] = field(default_factory=Counter)

    def observe(self, p: Words, q: Words, shape: bytes, start: int, width: int) -> None:
        """Align on the complete answer. Obtain relative columns by collapsing it."""
        end = start + width
        self.alone[shape[start + 1 : end + 1]] += 1
        self.flanked[shape[start : end + 2]] += 1
        collapsed = (*p[:start], "", *p[end:])
        for i, w in enumerate(q):
            for j in range(max(0, start - 16), min(len(collapsed), start + 17)):
                if w == collapsed[j]:
                    self.cells[(i + 1, j - start)] += 1
                    self.cells[(i - len(q), j - start)] += 1


class Opportunities(NamedTuple):
    """Denominators count all demonstrated questions at each passage."""

    alone: Counter[bytes]
    flanked: Counter[bytes]


def enumerate_forms(groups: Iterable[Evidence], rows: Counter[bytes]) -> Opportunities:
    """Count only forms that can meet the four-support test."""
    keep = {
        shape
        for g in groups
        for shape, n in g.alone.items()
        if n >= 4 and len(shape) <= 12
    }
    outside = {
        shape
        for g in groups
        for shape, n in g.flanked.items()
        if n >= 4 and len(shape) <= 14
    }
    counts = Opportunities(Counter(), Counter())
    for shape, n in rows.items():
        for width in range(1, 13):
            for i in range(len(shape) - width - 1):
                form = shape[i + 1 : i + width + 1]
                if form in keep:
                    counts.alone[form] += n
                framed = shape[i : i + width + 2]
                if framed in outside:
                    counts.flanked[framed] += n
    return counts


def examples() -> Iterator[Example]:
    """Use only the ordinary case-preserving three-row projection."""
    path = ROOT / "train" / "examples.jsonl"
    sealed(path)
    with path.open(encoding="utf-8") as f:
        for line in f:
            p, q, a = json.loads(line)
            yield tuple(p), tuple(q), tuple(a)


class Inputs(NamedTuple):
    """An arrangement of signed counts and collection shapes in the demonstrations."""

    groups: dict[Words, Evidence]
    exposure: Opportunities
    frequency: Counter[Words]
    diagnostics: Counter[str]


def build(records: Iterable[Example]) -> Inputs:
    """Keep the whole openings, but count only columns for active groups."""
    sizes: Counter[Words] = Counter()
    freq: Counter[Words] = Counter()
    rows: Counter[bytes] = Counter()
    grouped: dict[Words, list[tuple[Words, Words]]] = defaultdict(list)
    for p, q, a in records:
        question = fold(q)
        sizes.update(heads(question))
        freq[fold(a)] += 1
        grouped[p].append((question, a))
    groups = {w: Evidence() for w, n in sizes.items() if not w or n >= 128}
    counts: Counter[str] = Counter(inputs=freq.total(), passages=len(grouped))
    for row, entries in grouped.items():
        shape = shapes(row)
        rows[shape] += len(entries)
        p = fold(row)
        for q, a in entries:
            uses = positions(row, a)
            counts["sites"] += len(uses)
            counts["multiple"] += int(len(uses) > 1)
            counts["absent"] += int(not uses)
            for key in heads(q):
                if key in groups:
                    for i in uses:
                        groups[key].observe(p, q, shape, i, len(a))
    del grouped
    return Inputs(groups, enumerate_forms(groups.values(), rows), freq, counts)


class Sides(NamedTuple):
    """Each matching question position gives at most one vote per interval."""

    left: Boundary
    right: Boundary


def votes(p: Words, q: Words, observed: Columns, *, reverse: bool) -> Sides:
    """Store the best available contribution from each side for each question word."""
    left = [[] for _ in range(len(p) + 1)]
    right = [[] for _ in range(len(p) + 1)]
    for i, w in enumerate(q):
        sites = positions(p, (w,))
        if not sites:
            continue
        per_left = [0] * (len(p) + 1)
        per_right = [0] * (len(p) + 1)
        for d in chain(range(-16, 0), range(1, 17)):
            h = -d if reverse else d
            weight = observed[(i + 1, h)] + observed[(i - len(q), h)]
            if not weight:
                continue
            for j in sites:
                b = j - d + int(d > 0)
                if 0 <= b <= len(p):
                    side = per_left if d < 0 else per_right
                    side[b] = max(side[b], weight)
        for j in range(len(p) + 1):
            left[j].append(per_left[j])
            right[j].append(per_right[j])
    return Sides(left, right)


def weight(s: Sides, a: int, b: int) -> tuple[int, int]:
    """Give a question column shared on both sides just its strongest vote."""
    n = 0
    best = 0
    for x, y in zip(s.left[a], s.right[b], strict=True):
        z = max(y, x)
        n += z
        best = max(best, z)
    return n, best


def ratio(
    g: Evidence, all_sites: Opportunities, inside: bytes, outside: bytes
) -> tuple[int, int]:
    """Prefer repeated matching boundaries, otherwise use just the Masses within."""
    n = g.flanked[outside]
    if n >= 4:
        return n, all_sites.flanked[outside]
    n = g.alone[inside]
    if n >= 4:
        return n, all_sites.alone[inside]
    return 0, 1


@dataclass(slots=True)
class Choice:
    """A maximum by exact cross-products. Visit short intervals before long ones."""

    n: int = 0
    d: int = 1
    i: int = 0
    j: int = 0

    def try_site(self, i: int, j: int, a: int, b: int = 1) -> None:
        """Retain an earlier site on ties, abstain if no positive count."""
        if b <= 0:
            raise ValueError("Empty denominator for an observed form")
        if a * self.d > self.n * b:
            self.n, self.d, self.i, self.j = a, b, i, j


def decide(inputs: Inputs, row: Words, question: Words) -> dict[str, Words]:
    """Enumerate all contiguous real intervals of widths one through twelve."""
    p, q = fold(row), fold(question)
    shape = shapes(row)
    group = next(inputs.groups[h] for h in heads(q) if h in inputs.groups)
    direct = votes(p, q, group.cells, reverse=False)
    mirror = votes(p, q, group.cells, reverse=True)
    best = {
        name: Choice()
        for name in (
            "signed",
            "reflected_raw",
            "combined",
            "form",
            "single",
            "single_raw",
            "frequency",
            "one",
            "one_raw",
            "one_form",
            "reflected",
        )
    }
    for width in range(1, 13):
        for i in range(len(p) - width + 1):
            j = i + width
            count, strongest = weight(direct, i, j)
            opposite, _ = weight(mirror, i, j)
            n, d = ratio(group, inputs.exposure, shape[i + 1 : j + 1], shape[i : j + 2])
            best["signed"].try_site(i, j, count)
            best["reflected_raw"].try_site(i, j, opposite)
            best["combined"].try_site(i, j, count * n, d)
            best["form"].try_site(i, j, n, d)
            best["single"].try_site(i, j, strongest * n, d)
            best["single_raw"].try_site(i, j, strongest)
            best["frequency"].try_site(i, j, inputs.frequency[p[i:j]])
            best["reflected"].try_site(i, j, opposite * n, d)
            if width == 1:
                best["one"].try_site(i, j, count * n, d)
                best["one_raw"].try_site(i, j, count)
                best["one_form"].try_site(i, j, n, d)
    ranked = {key: row[v.i : v.j] for key, v in best.items()}
    ranked["combined"] = ranked["combined"] or ranked["signed"] or ranked["form"]
    ranked["single"] = ranked["single"] or ranked["single_raw"] or ranked["form"]
    ranked["one"] = ranked["one"] or ranked["one_raw"] or ranked["one_form"]
    ranked["reflected"] = (
        ranked["reflected"] or ranked["reflected_raw"] or ranked["form"]
    )
    ranked["first"] = row[:1]
    ranked["silent"] = ()
    return ranked


def run(split: str, step: int) -> Counter[str]:
    """Compare only against sealed predictions. No score or target is needed."""
    if step < 1:
        raise ValueError("Nonpositive step")
    files = methods(ROOT / "positions" / split, split)
    x = build(examples())
    common = (
        "signed",
        "combined",
        "reflected_raw",
        "single",
        "form",
        "one",
        "frequency",
        "reflected",
        "first",
        "silent",
    )
    ledgers = {k: output(files[k]) for k in common}
    totals = x.diagnostics
    for i, (p, q) in enumerate(visible(ROOT / split / "requests.jsonl")):
        expected = {k: next(ledger) for k, ledger in ledgers.items()}
        if i % step:
            continue
        answer = decide(x, p, q)
        for name in common:
            if answer[name] != expected[name]:
                raise ValueError(("Choice differs", i, name))
            totals[name] += 1
    if any(next(ledger, None) is not None for ledger in ledgers.values()):
        raise ValueError("Extra records")
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "reserve", "final"))
    parser.add_argument("--step", type=int, default=1)
    args = parser.parse_args()
    print(dict(run(args.split, args.step)))
