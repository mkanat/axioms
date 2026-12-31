"""Find paired changes of order, a middle Mass and an exterior Mass."""

from __future__ import annotations

import hashlib
from collections import Counter, defaultdict
from contextlib import ExitStack
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = Path("tmp/symbols")
SCRATCH = ROOT / "reversal"
SPLITS = tuple(SCRATCH / f"{part}.txt" for part in ("a", "b", "c"))
type Pair = tuple[str, str]
RULE_PATH = SCRATCH / "rule.tsv"


def split() -> None:
    """Assign entire training articles by ID, keeping one copy of each paragraph."""
    SCRATCH.mkdir(exist_ok=True)
    seen: set[bytes] = set()
    parts: dict[str, int] = {}
    with ExitStack() as stack:
        files = [stack.enter_context(p.open("w", encoding="utf-8")) for p in SPLITS]
        ids = stack.enter_context((ROOT / "wiki/train.ids").open(encoding="utf-8"))
        rows = stack.enter_context((ROOT / "wiki/train.txt").open(encoding="utf-8"))
        for name, row in zip(ids, rows, strict=True):
            digest = hashlib.sha256(row.casefold().encode()).digest()
            if digest in seen:
                continue
            seen.add(digest)
            if name not in parts:
                code = hashlib.sha256(name.strip().encode()).digest()
                parts[name] = int.from_bytes(code, "big") % len(files)
            files[parts[name]].write(row)


def rows(path: Path) -> Iterator[list[str]]:
    """Read the case-preserving text one paragraph at a time."""
    with path.open(encoding="utf-8") as stream:
        for row in stream:
            yield row.split()


def vocabulary(path: Path, limit: int = 64) -> set[str]:
    """Keep highly recurrent Masses out of the two variable endpoint positions."""
    counts: Counter[str] = Counter()
    for row in rows(path):
        counts.update(word.casefold() for word in row)
    print(path, counts.total(), "tokens")
    return {word for word, _ in counts.most_common(limit)}


@dataclass(frozen=True, slots=True)
class Rule:
    """Learned middle Masses m, n and outer Mass p for p X m Y versus Y n X."""

    m: str
    n: str
    p: str


def triples(path: Path, common: set[str]) -> Iterator[tuple[Pair, bool, str, str, str]]:
    """Align a lower-initial X with an upper-initial Y in either order."""
    for row in rows(path):
        for i in range(1, len(row) - 1):
            left, mid, right = row[i - 1 : i + 2]
            if not (
                left.isalpha()
                and right.isalpha()
                and left[0].isupper() != right[0].isupper()
            ):
                continue
            if (
                mid in {left, right}
                or left.casefold() in common
                or right.casefold() in common
            ):
                continue
            before = row[i - 2] if i >= 2 else ""
            after = row[i + 2] if i + 2 < len(row) else ""
            forward = right[0].isupper()
            pair = (left, right) if forward else (right, left)
            yield pair, forward, mid, before, after


def centers(path: Path, common: set[str]) -> tuple[Pair, set[Pair]]:
    """Retain every distinct observation, then superimpose the two orders."""
    a: dict[Pair, set[str]] = defaultdict(set)
    b: dict[Pair, set[str]] = defaultdict(set)
    for pair, forward, mid, _, _ in triples(path, common):
        (a if forward else b)[pair].add(mid)
    print("Distinct endpoints", len(a), len(b))
    for table in (a, b):
        exposure: Counter[str] = Counter()
        for group in table.values():
            exposure.update(group)
        print("By number of endpoint pairs", exposure.most_common(3))
    counts: Counter[Pair] = Counter()
    both = a.keys() & b.keys()
    for pair in both:
        counts.update(product(a[pair], b[pair]))
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    print("By number of shared pairs", ranked[:5])
    m, n = ranked[0][0]
    return (m, n), {pair for pair in both if m in a[pair] and n in b[pair]}


def discover(path: Path, common: set[str]) -> Rule:
    """Ask which position just outside the intervals agrees most often."""
    (m, n), pairs = centers(path, common)
    outer: dict[Pair, set[Pair]] = defaultdict(set)
    for pair, forward, mid, before, after in triples(path, common):
        if pair in pairs and mid == (m if forward else n):
            side = "first" if forward else "second"
            outer[pair].add((side + " left", before))
            outer[pair].add((side + " right", after))
    counts: Counter[Pair] = Counter()
    for group in outer.values():
        counts.update(group)
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    print("Shared pairs by outer position", ranked[:5])
    (side, p), _ = ranked[0]
    if side != "first left" or not p:
        raise ValueError(
            "Different outside position. This follow-up studies the first left flank."
        )
    return Rule(m, n, p)


def learn() -> tuple[Rule, set[str]]:
    """Store the discovery result separately from all evaluation data."""
    common = vocabulary(SPLITS[0])
    rule = discover(SPLITS[0], common)
    RULE_PATH.write_text(
        "\t".join((rule.m, rule.n, rule.p, *sorted(common))) + "\n", encoding="utf-8"
    )
    return rule, common


@dataclass(slots=True)
class Evidence:
    """Observed Positions of each Mass relative to p in discovery articles."""

    count: Counter[str] = field(default_factory=Counter)
    before: Counter[str] = field(default_factory=Counter)
    after: Counter[str] = field(default_factory=Counter)

    def choices(self, word: str) -> dict[str, bool]:
        """Return true when the first Mass should stay outside the moving Collection."""
        return {
            "whole": False,
            "nearest": True,
            "switch": 10 * self.before[word] >= self.count[word] > 0,
            "reflected": 10 * self.after[word] >= self.count[word] > 0,
            "case": self.count[word.casefold()] > self.count[word],
        }


def evidence(rule: Rule) -> Evidence:
    """Count both signs at distance one, retaining original case."""
    found = Evidence()
    for row in rows(SPLITS[0]):
        found.count.update(row)
        for i, word in enumerate(row):
            if word == rule.p:
                if i:
                    found.before[row[i - 1]] += 1
                if i + 1 < len(row):
                    found.after[row[i + 1]] += 1
    return found


def read() -> tuple[Rule, set[str]]:
    """Load the one rule and its exposure exclusions from the first article set."""
    m, n, p, *common = RULE_PATH.read_text(encoding="utf-8").strip().split("\t")
    return Rule(m, n, p), set(common)


if __name__ == "__main__":
    split()
    learn()
    for part in SPLITS[1:]:
        print(discover(part, vocabulary(part)))
