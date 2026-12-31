"""Construct and blind sentence rewrites from observed movement and written Mass."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.movement.moves import (
    ROOT,
    SMALL,
    assignments,
    common_ending,
    discover,
    replication,
    windows,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.movement.moves import Movement

OUT = ROOT / "movement"


@dataclass(frozen=True)
class Change:
    """Move an intact block A over B while keeping X and Y fixed."""

    source: str
    words: tuple[str, ...]
    index: int
    frame: tuple[str, str, str, str]
    first: bool

    def swap(self) -> str:
        """Exchange the original tokens, retaining spelling, case and punctuation."""
        _, a, b, _ = self.frame
        left, right = (a, b) if self.first else (b, a)
        i = self.index
        j = i + len(left.split())
        k = j + len(right.split())
        w = self.words
        return " ".join(w[:i] + w[j:k] + w[i:j] + w[k:])

    def key(self) -> str:
        """Use a stable identifier that hides the method from raters."""
        return hashlib.sha256(f"{self.source}|{self.swap()}".encode()).hexdigest()[:12]

    def reversed_blocks(self) -> str:
        """Return the new internal order."""
        _, a, b, _ = self.frame
        return f"{b} {a}" if self.first else f"{a} {b}"


def exchanges(source: str, line: str) -> Iterator[Change]:
    """Enumerate the two moving roles for each legal choice of block widths."""
    words = tuple(line.split())
    t = line.casefold().split()
    for i in range(1, len(t) - 2):
        for size in (2, 3):
            block = t[i : i + size]
            if (
                i + size >= len(t)
                or len(set(block)) < size
                or not all(w.isalpha() for w in t[i - 1 : i + size + 1])
            ):
                continue
            x, y = t[i - 1], t[i + size]
            for j in range(1, size):
                a, b = " ".join(block[:j]), " ".join(block[j:])
                yield Change(source, words, i, (x, a, b, y), first=True)
                yield Change(source, words, i, (x, b, a, y), first=False)


def proposals(split: str, training: Movement, ending: str) -> Iterator[Change]:
    """Require direct movement or a pivot with two other aligned movers."""
    left: dict[tuple[str, str], set[str]] = defaultdict(set)
    right: dict[tuple[str, str], set[str]] = defaultdict(set)
    for (a, b), pairs in training.frames.items():
        if a.isalpha() and a.endswith(ending):
            for x, y in pairs:
                left[(x, b)].add(a)
                right[(b, y)].add(a)
    for name in SMALL:
        with (ROOT / name / f"{split}.txt").open(encoding="utf-8") as rows:
            for n, line in enumerate(rows):
                for change in exchanges(f"{name}/{n}", line):
                    x, a, b, y = change.frame
                    direct = (a, b) in training.frames
                    if (direct and training.rate(a)) or (
                        not direct
                        and " " not in a + b
                        and len(left.get((x, b), set()) | right.get((b, y), set())) >= 2
                    ):
                        yield change


def candidates(split: str, training: Movement, ending: str) -> dict[str, list[Change]]:
    """Reject attested outputs and require a witnessed stationary row X B Y."""
    unique: dict[tuple[tuple[str, str, str, str], bool], Change] = {}
    needed = set[str]()
    for c in proposals(split, training, ending):
        unique.setdefault((c.frame, c.first), c)
        x, _, b, y = c.frame
        needed.update(
            (f"{x} {b} {y}", c.reversed_blocks(), f"{x} {c.reversed_blocks()} {y}")
        )
    seen = set[str]()
    for width in range(2, 6):
        seen.update(needed.intersection(windows(0, width)))
    groups: dict[str, list[Change]] = defaultdict(list)
    for c in unique.values():
        x, a, b, y = c.frame
        if f"{x} {b} {y}" not in seen or f"{x} {c.reversed_blocks()} {y}" in seen:
            continue
        if (a, b) in training.frames:
            groups["phrase" if " " in a + b else "direct"].append(c)
        elif c.reversed_blocks() not in seen:
            groups["transfer" if a.endswith(ending) else "control"].append(c)
    return groups


def sample(
    groups: dict[str, list[Change]], training: Movement
) -> dict[str, list[Change]]:
    """Select disjoint source rows and at most three rewrites per mover per group."""
    result: dict[str, list[Change]] = defaultdict(list)
    used = set[str]()
    for group, limit in (("transfer", 40), ("direct", 40), ("phrase", 20)):
        frequencies = Counter[str]()
        for c in sorted(
            groups[group],
            key=lambda c: (
                0 if group == "transfer" else -training.rate(c.frame[1]),
                c.key(),
            ),
        ):
            _, a, b, _ = c.frame
            if c.source in used or frequencies[a] >= 3:
                continue
            if group == "transfer":
                target = training.counts[a]
                matches = [
                    other
                    for other in groups["control"]
                    if other.source not in used
                    and other.source != c.source
                    and other.frame[2] == b
                    and other.first == c.first
                    and frequencies[other.frame[1]] < 3
                ]
                if not matches:
                    continue
                control = min(
                    matches,
                    key=lambda other: (
                        abs(training.counts[other.frame[1]] - target),
                        other.key(),
                    ),
                )
                result["control"].append(control)
                frequencies[control.frame[1]] += 1
                used.add(control.source)
            result[group].append(c)
            used.add(c.source)
            frequencies[a] += 1
            if len(result[group]) == limit:
                break
    return result


def output(selected: dict[str, list[Change]], split: str, training: Movement) -> None:
    """Save the blind packet locally and tabulate any previously recorded grades."""
    packet = sorted(
        f"{c.key()}\t{' '.join(c.words)}\t{c.swap()}\n"
        for cases in selected.values()
        for c in cases
    )
    (OUT / f"{split}.tsv").write_text("".join(packet), encoding="utf-8")
    if split != "test":
        return
    rows = (
        Path(__file__)
        .with_name("judgments.tsv")
        .read_text(encoding="utf-8")
        .splitlines()
    )
    grades = {k: a + b for k, a, b in (line.split() for line in rows)}
    if len(grades) != len(packet) or grades.keys() != {
        c.key() for cases in selected.values() for c in cases
    }:
        raise ValueError("Stale judgments")
    for group, cases in selected.items():
        print(group, Counter(grades[c.key()] for c in cases))
        new = [c for c in cases if not training.shifts[c.frame[1]]]
        if new:
            print("Without previous movement", Counter(grades[c.key()] for c in new))
    paired = Counter[tuple[bool, bool]]()
    for a, b in zip(selected["transfer"], selected["control"], strict=True):
        fa, fb = training.counts[a.frame[1]], training.counts[b.frame[1]]
        if max(fa, fb) <= 2 * min(fa, fb):
            paired[(grades[a.key()] == "rr", grades[b.key()] == "rr")] += 1
    print(
        "Both retain, transfer vs control within a factor of two in frequency", paired
    )


def corroborate(selected: dict[str, list[Change]]) -> None:
    """Search the other Wiki partitions for the new block order, with and without X,Y."""
    blocks = {c.reversed_blocks() for cases in selected.values() for c in cases}
    starts = {tuple(b.split()[:2]) for b in blocks}
    seen = set[str]()
    full: dict[str, int] = {}
    with (ROOT / "wiki/train.txt").open(encoding="utf-8") as wiki:
        for n, (line, fold) in enumerate(zip(wiki, assignments(), strict=True)):
            if fold not in {1, 2, 3, 4}:
                continue
            words = line.casefold().split()
            for i, pair in enumerate(pairwise(words)):
                if pair not in starts:
                    continue
                for width in (2, 3):
                    block = " ".join(words[i : i + width])
                    if block not in blocks or i + width > len(words):
                        continue
                    seen.add(block)
                    if i and i + width < len(words):
                        full.setdefault(f"{words[i - 1]} {block} {words[i + width]}", n)
    for name, cases in selected.items():
        found = {
            c.key(): full[f]
            for c in cases
            if (f := f"{c.frame[0]} {c.reversed_blocks()} {c.frame[-1]}") in full
        }
        print(
            name,
            "blocks found",
            sum(c.reversed_blocks() in seen for c in cases),
            "with flanks at",
            found,
        )


def main() -> None:
    """Run discovery, construct unseen orders, and optionally repeat on fresh text."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", default="test", choices=("dev", "test"))
    parser.add_argument("--replicate", action="store_true")
    args = parser.parse_args()
    training = discover(0)
    for words in (training.leading(), training.leading(phrases=True)):
        for word in words:
            print(
                word,
                training.shifts[word],
                training.counts[word],
                round(1000 * training.rate(word), 2),
            )
    ending = common_ending(training.leading())
    print("Common ending", ending)
    OUT.mkdir(exist_ok=True, parents=True)
    with (OUT / "witnesses.tsv").open("w", encoding="utf-8") as out:
        for (a, b), frames in sorted(training.frames.items()):
            for x, y in sorted(frames):
                out.write(f"{x}\t{a}\t{b}\t{y}\n")
    groups = candidates(args.split, training, ending)
    selected = sample(groups, training)
    for group, cases in selected.items():
        print(group, len(cases), "of", len(groups[group]))
        for c in cases:
            print(c.key(), c.source, c.frame, c.swap())
    output(selected, args.split, training)
    if args.replicate:
        corroborate(selected)
        for fold in range(1, 5):
            replication(training, ending, fold)


if __name__ == "__main__":
    main()
