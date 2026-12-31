"""Reconstruct held-out rows from bags of words, or order a supplied bag."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import islice, pairwise, permutations, product
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.ordering.orders import END, START, Orders

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.ordering.orders import Row

LENGTHS = range(4, 9)
RARE = 5


def marked(directory: Path, split: str) -> Iterator[tuple[Row, str]]:
    """Erase case and the last stop, retaining all other training Masses."""
    with (directory / f"{split}.txt").open(encoding="utf-8") as source:
        for line in source:
            row = tuple(line.casefold().split())
            mark = row[-1] if row[-1] in {".", "?", "!"} else ""
            if mark:
                row = row[:-1]
            elif split != "train":
                continue
            if row and (
                split == "train" or (len(row) in LENGTHS and all(map(str.isalpha, row)))
            ):
                yield row, mark


def read(directory: Path, split: str) -> Iterator[Row]:
    """Expose the original row independently of its terminal mark."""
    for row, _ in marked(directory, split):
        yield row


def audit(
    rows: list[Row], bags: set[Row]
) -> tuple[set[Row], set[tuple[str, str, int]]]:
    """Find any contiguous training copy and index the requested signed gaps."""
    queries = {pair for bag in bags for pair in permutations((*bag, START, END), 2)}
    copies: set[Row] = set()
    seen: set[tuple[str, str, int]] = set()
    sizes = {len(b) for b in bags}
    for words in rows:
        full = (START, *words, END)
        for i, x in enumerate(full):
            for d, y in enumerate(full[i + 1 : i + LENGTHS.stop], 1):
                if (x, y) in queries:
                    seen.add((x, y, d))
            for size in sizes:
                if (
                    i + size <= len(full) - 1
                    and (bag := tuple(sorted(full[i : i + size]))) in bags
                ):
                    copies.add(bag)
    return copies, seen


def inventories(
    rows: list[Row], bags: set[Row]
) -> Iterator[tuple[str, dict[str, str], Counter[Row]]]:
    """Align directly, then transfer positions of other words to rare Masses."""
    frequencies = Counter(w for row in rows for w in (*row, START, END))
    predecessor: dict[str, Counter[str]] = defaultdict(Counter)
    successor: dict[str, Counter[str]] = defaultdict(Counter)
    for row in rows:
        for x, y in pairwise((START, *row, END)):
            predecessor[y][x] += 1
            successor[x][y] += 1
    words = {w for bag in bags for w in bag} | {START, END}

    def leaders(neighbors: Counter[str]) -> Row:
        high = max(neighbors.values(), default=0)
        return tuple(sorted(w for w, c in neighbors.items() if c == high))

    def group(w: str, mode: str) -> str:
        if mode == "first":
            return f"<{w[:2]}->"
        if mode == "last":
            return f"<-{w[-2:]}>"
        if mode == "role":
            return f"<{leaders(predecessor[w])},{leaders(successor[w])}>"
        return "<any>"

    for mode in ("direct", "any", "role", "first", "last"):
        names = {
            w: group(w, mode)
            if mode != "direct" and w.isalpha() and frequencies[w] <= RARE
            else w
            for w in words
        }
        donors = set(names.values()) - words
        # An occurrence can witness both an exact and a transferred placement.
        aliases: dict[str, list[str]] = {}
        counts: Counter[Row] = Counter()
        for w, total in frequencies.items():
            labels = [w] if w in words else []
            if (
                donors
                and total > RARE
                and w.isalpha()
                and (label := group(w, mode)) in donors
            ):
                labels.append(label)
            aliases[w] = labels
            for label in labels:
                counts[(label,)] += total
        requested = {
            event
            for bag in bags
            for k in (2, 3)
            for event in permutations((START, *(names[w] for w in bag), END), k)
        }
        for row in rows:
            options = [aliases[w] for w in (START, *row, END)]
            for i, (a, b) in enumerate(pairwise(options)):
                if not (a and b):
                    continue
                counts.update(p for p in product(a, b) if p in requested)
                if i + 2 < len(options):
                    counts.update(
                        t for t in product(a, b, options[i + 2]) if t in requested
                    )
        yield mode, names, counts


@dataclass
class Scores:
    """Accumulate fractional whole-row and position credit."""

    n: int = 0
    nonempty: int = 0
    admitted: int = 0
    tied: int = 0
    unique_hits: int = 0
    credit: float = 0
    slots: float = 0
    words: int = 0

    def add(self, row: Row, outcome: tuple[float, float, int]) -> None:
        """Give each distinct top order the same share."""
        hit, slots, count = outcome
        self.n += 1
        self.nonempty += count > 0
        self.admitted += hit > 0
        self.tied += count > 1
        self.unique_hits += hit == 1
        self.credit += hit
        self.slots += slots
        self.words += len(row)

    def report(self, group: str, mode: str) -> None:
        """Print raw denominators next to percentages."""
        print(
            group,
            mode,
            self.n,
            self.nonempty,
            self.admitted,
            self.tied,
            self.unique_hits,
            f"{self.credit:.3f}",
            f"{self.credit / self.n:.2%}",
            self.words,
            f"{self.slots:.3f}",
            f"{self.slots / self.words:.2%}",
        )


def construct(directory: Path, bag: Row) -> None:
    """Display tied orders and the counts supporting the first one shown."""
    rows = list(read(directory, "train"))
    space = Orders(len(bag))
    for mode, names, counts in inventories(rows, {bag}):
        _, mask = space.rank(tuple(names[w] for w in bag), counts, normalized=True)
        top = list(islice(space.display(bag, mask), 3))
        _, _, n = space.credit(bag, bag, mask)
        print(
            mode,
            n,
            "best order" if n == 1 else "tied best orders",
            " | ".join(" ".join(r) for r in top),
        )
        seq = (START, *(names[w] for w in top[0]), END)
        print("   ", *seq)
        print("    occurrences", *[counts[(w,)] for w in seq])
        print("    pair counts", *[counts[p] for p in pairwise(seq)])
        print("    joint counts", *[counts[seq[i : i + 3]] for i in range(len(bag))])
        if mode == "direct" and all(counts[(w,)] > RARE for w in bag):
            break


def categories(target: Row, counts: Counter[Row]) -> list[str]:
    """Stratify results by the evidence available for the original row."""
    groups = ["all", str(len(target))]
    if len(set(target)) != len(target):
        groups.append("repeats")
    if any(counts[(w,)] <= RARE for w in target):
        groups.append("rare")
    if any(not counts[(w,)] for w in target):
        groups.append("unseen")
    else:
        covered = all(counts[p] for p in pairwise((START, *target, END)))
        groups.append("covered" if covered else "missing")
    return groups


def measure(directory: Path, split: str, *, examples: bool) -> None:
    """Order the supplied Masses without referring to their true positions."""
    rows = list(read(directory, "train"))
    held = list(dict.fromkeys(read(directory, split)))
    bags = {tuple(sorted(r)) for r in held}
    copies, seen = audit(rows, bags)
    held = [r for r in held if tuple(sorted(r)) not in copies]
    print("training copies excluded", len(copies), "distinct rows retained", len(held))
    orders = {n: Orders(n) for n in {len(row) for row in held}}
    stats: dict[tuple[str, str], Scores] = defaultdict(Scores)
    groups: dict[Row, list[str]] = {}
    for mode, names, counts in inventories(rows, bags):
        for target in held:
            bag = tuple(sorted(target))
            space = orders[len(bag)]
            results: dict[str, int] = {}
            if mode == "direct":
                results["pairs"], results["joint"] = space.rank(
                    bag, counts, normalized=False
                )
                results["normalized_pairs"], results[mode] = space.rank(
                    bag, counts, normalized=True
                )
                results.update(space.geometry(bag, seen, results[mode]))
                groups[target] = categories(target, counts)
            else:
                _, results[mode] = space.rank(
                    tuple(names[w] for w in bag), counts, normalized=True
                )
            for method, mask in results.items():
                if examples and method in {"direct", "last", "extended"}:
                    predicted = " | ".join(
                        " ".join(r) for r in islice(space.display(bag, mask), 3)
                    )
                    print(method, " ".join(target), "=>", predicted)
                result = space.credit(bag, target, mask)
                for group in groups[target]:
                    stats[(group, method)].add(target, result)
    print(
        "group method N nonempty admitted tied unique_hits credit exact words slots placed"
    )
    for (group, method), report in sorted(
        stats.items(), key=lambda entry: (entry[0][0] != "all", entry[0][0])
    ):
        if group in {"all", "unseen", "rare"} or method in {"direct", "last"}:
            report.report(group, method)


def main() -> None:
    """Run with either an unordered bag or a corpus split."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=("brown", "books"))
    parser.add_argument("--split", choices=("dev", "test"), default="test")
    parser.add_argument("--bag", nargs="+", default=[])
    parser.add_argument("--examples", action="store_true")
    args = parser.parse_args()
    prompt = tuple(w.casefold() for w in args.bag)
    if prompt and (len(prompt) not in LENGTHS or not all(map(str.isalpha, prompt))):
        parser.error("Pass 4 to 8 alphabetic words.")
    directory = Path("tmp/symbols") / args.corpus
    if prompt:
        construct(directory, tuple(sorted(prompt)))
    else:
        measure(directory, args.split, examples=args.examples)


if __name__ == "__main__":
    main()
