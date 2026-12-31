"""Check complete author targets and emitted endings against the raw source rows."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import islice, pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import TATOEBA
from ai.training.bridges.prefix.index import HERE
from ai.training.bridges.prefix.requests import source, tasks
from ai.training.bridges.prefix.write import path
from ai.training.bridges.sets import read
from ai.training.bridges.tables import PG

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

END = ""
HORIZONS = (1, 2, 3, 6)
type Tail = tuple[str, ...]


@dataclass(slots=True)
class Node:
    """Count occurrences of each requested prefix, including distinct books."""

    children: dict[str, Node] = field(default_factory=dict)
    count: int = 0
    books: int = 0
    last: int = -1

    def request(self, words: Tail) -> Node:
        """Share storage between all queries with the same beginning."""
        node = self
        for word in words:
            if word not in node.children:
                node.children[word] = Node()
            node = node.children[word]
        return node

    def get(self, words: Tail) -> Node:
        """Require that the query was registered before scanning."""
        node = self
        for word in words:
            node = node.children[word]
        return node

    def match(self, book: int, row: list[str], start: int) -> None:
        """Extend to the end of the requested path or the paragraph, whichever is first."""
        node = self
        while start < len(row) and row[start] in node.children:
            node = node.children[row[start]]
            node.count += 1
            if node.last != book:
                node.books += 1
                node.last = book
            start += 1


class Case(NamedTuple):
    """Use the original spellings even when several unfamiliar words encode alike."""

    u: str
    x: str
    donors: Tail
    counts: tuple[int, ...]
    target: Tail
    replies: dict[str, Tail]
    location: tuple[str, int, int] | None = None

    def active(self, name: str) -> Tail:
        """List the donors that can supply an ending for this version of Swap."""
        return tuple(
            y
            for j, y in enumerate(self.donors)
            if self.counts[j] and name in {"swapall", f"swap{j}"}
        )


class Scan:
    """Use a literal prefix tree and another allowing one word after u."""

    def __init__(self) -> None:
        """Start with no observations."""
        self.exact = Node()
        self.gap = Node()

    def ask(self, q: Case) -> None:
        """Register the author's targets and the actual outputs before counting."""
        self.exact.request((q.u, q.x))
        self.exact.request((q.x, *q.target))
        self.gap.request((q.u, *q.target))
        for y in q.donors:
            self.exact.request((q.u, y, *q.target))
        for name, tail in q.replies.items():
            self.exact.request((q.x, *tail))
            for y in q.active(name):
                self.exact.request((q.u, y, *tail))

    def observe(self, book: int, paragraph: list[str]) -> None:
        """Keep End as a possible follower and require a real token in the gap."""
        row = [*paragraph, END]
        exact, gap = self.exact.children, self.gap.children
        for i, word in enumerate(paragraph):
            if word in exact:
                exact[word].match(book, row, i + 1)
            if i + 2 < len(row) and word in gap:
                gap[word].match(book, row, i + 2)

    def books(self, folder: Path, limit: int = 100_000_000) -> None:
        """Stop after the first complete book reaching the original token budget."""
        total = book = 0
        with (
            (folder / "books.tsv").open(encoding="utf-8") as ledger,
            (folder / "train.txt").open(encoding="utf-8") as text,
            (folder / "train.ids").open(encoding="utf-8") as ids,
        ):
            for line in ledger:
                split, name, n, count, _ = line.split()
                if split != "train":
                    continue
                seen = 0
                for row in islice(text, int(n)):
                    if next(ids).strip() != name:
                        raise ValueError("Changed book order")
                    words = row.casefold().split()
                    self.observe(book, words)
                    seen += len(words)
                if seen != int(count):
                    raise ValueError("Unexpected book length")
                book += 1
                total += seen
                if total >= limit:
                    return
        raise ValueError("Insufficient source text")

    def verify(self, q: Case, stats: Counter[str]) -> None:
        """Require each complete output to have a single witness in its allowed source."""
        if self.exact.get((q.u, q.x)).count:
            raise ValueError("Visible pair found in B")
        if tuple(self.exact.get((q.u, y)).count for y in q.donors) != q.counts:
            raise ValueError("Wrong donor counts")
        for name, tail in q.replies.items():
            direct = self.exact.get((q.x, *tail))
            active = q.active(name)
            if active:
                if not any(self.exact.get((q.u, y, *tail)).count for y in active):
                    raise ValueError(f"{name} lost its source")
                stats[name + "_borrowed"] += 1
                stats[name + "_new_first"] += self.exact.get((q.x, tail[0])).count == 0
                stats[name + "_new_full"] += direct.count == 0
            elif not direct.count or (
                name.startswith("swap") and tail != q.replies["earlier"]
            ):
                raise ValueError(
                    f"{name} lacks a direct witness or used the wrong fallback"
                )
            stats["verified"] += 1

    def ceiling(self, q: Case, n: int) -> dict[str, int]:
        """Count an available source once, regardless of how many times it appeared."""
        target = q.target[:n]
        if len(target) < n:
            raise ValueError("Short target")
        direct = self.exact.get((q.x, *target))
        x = direct.count > 0
        active = q.counts[0] > 0
        donors = [self.exact.get((q.u, y, *target)).count > 0 for y in q.donors]
        first, pooled = donors[0], any(donors)
        gap = self.gap.get((q.u, *target)).count > 0
        return {
            "n": 1,
            "x": x,
            "x_two_books": direct.books >= 2,
            "active": active,
            "active_x": active and x,
            "donor": first,
            "swap0": first if active else x,
            "either": first or x,
            "new_hit": not x and q.replies["swap0"][:n] == target,
            "any_donor": pooled,
            "swapall": pooled if any(q.counts) else x,
            "either_any": pooled or x,
            "new_hit_all": not x and q.replies["swapall"][:n] == target,
            "gap": gap,
            "either_gap": gap or x,
        }


def decode(guesses: dict[str, list[int]], names: list[str]) -> dict[str, Tail]:
    """Require six steps or an earlier End and reject out-of-range spellings."""
    fixed = {"earlier", "last", "keep", "backward"}
    for method in ("boost", "align", "concur", "swap"):
        fixed.update(method + suffix for suffix in ("0", "1", "2", "all"))
    if guesses.keys() != fixed:
        raise ValueError("Incomplete methods")
    output = {}
    for label, steps in guesses.items():
        if (
            not 1 <= len(steps) <= 6
            or any(type(n) is not int or not 0 <= n < len(names) for n in steps)
            or 0 in steps[:-1]
            or (len(steps) < 6 and steps[-1])
        ):
            raise ValueError(f"Invalid continuation from {label}")
        output[label] = tuple(names[i] for i in steps)
    return output


def cases(corpus: str, split: str) -> Iterator[Case]:
    """Decode the saved replies and recover author endings from the held-out rows."""
    names = (HERE / "words").read_text(encoding="utf-8").splitlines()
    ids = {w: i for i, w in enumerate(names)}
    if len(ids) != len(names) or ids.get(END) != 0:
        raise ValueError("Invalid spelling table")
    groups = read()
    requests = tasks(source(corpus), split, Counter())
    with path(corpus, split).open(encoding="utf-8") as replies:
        for q, line in zip(requests, replies, strict=True):
            row, cut, (visible, alternatives), _, guesses = json.loads(line)
            g = groups[q.group]
            order = (g.winner, *(j for j in range(3) if j != g.winner))
            # In each pairing the two indices differ by the same XOR mask, 1, 2 or 3.
            partners = [q.last ^ (k + 1) for k in order]
            donors = tuple(g.words[j] for j in partners)
            support = tuple(q.support[j] for j in partners)
            if (
                (row, cut) != (q.row, q.cut)
                or visible != [ids.get(w, -1) for w in q.words]
                or alternatives != [ids[y] for y in donors]
            ):
                raise ValueError("Changed prefix or donors")
            yield Case(
                q.words[-2],
                q.words[-1],
                donors,
                support,
                (*q.actual, END)[:6],
                decode(guesses, names),
                (q.source, q.row, q.cut),
            )


def check_a(data: Sequence[Case]) -> None:
    """Reject repetitions of the visible pair in any training utterance."""
    blocked = {(q.u, q.x) for q in data}
    with (TATOEBA / "train.txt").open(encoding="utf-8") as stream:
        for line in stream:
            row = line.casefold().split()
            if any(pair in blocked for pair in pairwise(row)):
                raise ValueError("Visible pair found in A")


def report(corpus: str, split: str, *, show_new: bool = False) -> None:
    """Replay only after the writer has produced a complete prediction file."""
    data = list(cases(corpus, split))
    check_a(data)
    scan = Scan()
    for q in data:
        scan.ask(q)
    scan.books(PG)
    stats: Counter[str] = Counter()
    results: dict[int, Counter[str]] = defaultdict(Counter)
    for q in data:
        scan.verify(q, stats)
        for h in HORIZONS:
            if len(q.target) >= h:
                row = scan.ceiling(q, h)
                results[h].update(row)
                if show_new and row["donor"] and not row["x"]:
                    print(
                        q.location,
                        (q.u, q.x),
                        q.donors[0],
                        q.target[:h],
                        "hit" if row["new_hit"] else "miss",
                    )
    print(corpus, split, dict(stats))
    for h in HORIZONS:
        print(h, dict(results[h]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", default="dev", choices=("dev", "test"))
    parser.add_argument("--corpus", default="pg19", choices=("pg19", "brown", "wiki"))
    parser.add_argument(
        "--show-new",
        action="store_true",
        help="Show every author target reachable via the learned donor but absent after x.",
    )
    args = parser.parse_args()
    report(args.corpus, args.split, show_new=args.show_new)
