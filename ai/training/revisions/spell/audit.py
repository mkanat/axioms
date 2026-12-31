"""Independently check every compiled training row in the pilot or a small fixture."""

from __future__ import annotations

from collections import Counter, defaultdict
from contextlib import ExitStack
from typing import TYPE_CHECKING

from ai.training.revisions.spell.catalog import Table
from ai.training.revisions.spell.prefix import SPANS, Site
from ai.training.revisions.spell.prepare import BASE

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.spell.spelling import Words

type Fields = tuple[str | int, ...]


def positions(old: Words, new: Words) -> Iterator[Site]:
    """Rescan the matching suffix independently from each candidate at each cut."""
    starts: dict[str, list[int]] = defaultdict(list)
    for k, word in enumerate(old, 1):
        starts[word].append(k)
    yield Site(0, 0, beginning=True, tied=False)
    same = True
    for j, word in enumerate(new, 1):
        if same and j <= len(old) and old[j - 1] == word:
            yield Site(j, j, beginning=True, tied=False)
            continue
        same = False
        if word not in starts:
            yield Site(0, 0, beginning=False, tied=False)
            continue
        evidence = {}
        for i in starts[word]:
            length = 1
            while length < min(i, j) and old[i - length - 1] == new[j - length - 1]:
                length += 1
            evidence[i] = length
        best = max(evidence.values())
        tied = [p for p, n in evidence.items() if n == best]
        winner = min(tied, key=lambda p: (abs(p - j), p))
        yield Site(winner, best, beginning=False, tied=len(tied) > 1)


class Check:
    """Consume the old and new spellings and the compiled ledgers once."""

    def __init__(self, folder: Path, files: ExitStack) -> None:
        """Retain only a pilot-sized list of changed intervals for checking counts."""
        self.folder = folder
        self.streams = {
            key: files.enter_context((folder / (key + ".tsv")).open(encoding="utf-8"))
            for key in ("intervals", "next", "multiple", "seams", "openings")
        }
        self.events: list[tuple[str, str, str, str, str]] = []
        self.counts: Counter[str] = Counter()
        self.old: Counter[str] = Counter()
        self.new: Counter[str] = Counter()

    def expect(self, ledger: str, fields: Fields) -> None:
        """Reject omissions, duplicates, reordered entries and text differences."""
        line = "\t".join(str(x) for x in fields) + "\n"
        actual = next(self.streams[ledger], "")
        if actual != line:
            raise ValueError((ledger, line, actual))
        self.counts[ledger] += 1

    def compare(self, page: str, row: str, a: Words, b: Words) -> bool:
        """Recover the training intervals using complete word slices."""
        retained = False
        old = (*a, "", "")
        new = (*b, "")
        for j, pos in enumerate(positions(a, b)):
            i = pos.pos
            if not pos.anchored or i == len(a) or j == len(b) or a[i] == b[j]:
                continue
            left = a[i - 1] if i else ""
            x, y = a[i], b[j]
            meta = (page, row, i, j)
            if x[1:] == y[1:]:
                self.expect("next", (*meta, x, y, old[i + 1], new[j + 1]))
            if x.startswith(y) or y.startswith(x):
                self.expect("seams", (*meta, left, *old[i : i + 3], y, new[j + 1]))
            for w in range(2, 7):
                if i + w + 2 > len(a) or j + w + 2 > len(b):
                    continue
                if any(a[i + h] == b[j + h] for h in range(w)):
                    continue
                if a[i + w : i + w + 2] == b[j + w : j + w + 2]:
                    self.expect(
                        "multiple",
                        (*meta, " ".join(a[i : i + w]), " ".join(b[j : j + w])),
                    )
            for w, v in SPANS:
                if i + w + 2 > len(a) or j + v + 2 > len(b):
                    continue
                if a[i + w : i + w + 2] != b[j + v : j + v + 2]:
                    continue
                first = " ".join(a[i : i + w])
                second = " ".join(b[j : j + v])
                if first.rpartition(" ")[2] == second.rpartition(" ")[2]:
                    continue
                last = old[i + w]
                self.expect("intervals", (*meta, left, first, second, last))
                self.events.append((page, first, left, last, second))
                u, t = first.encode(), second.encode()
                retained |= u[0] == t[0] or u[-1] == t[-1]
        return retained

    def process(self, source: Path) -> None:
        """Count even unchanged article tokens and inspect all possible changes."""
        with source.open(encoding="utf-8") as src:
            for line in src:
                fields = tuple(line.rstrip("\n").split("\t"))
                page, _, row, _, x, y = fields
                a, b = tuple(x.split()), tuple(y.split())
                self.old.update(a)
                self.new.update(b)
                self.counts["pairs"] += 1
                if x == y:
                    self.counts["unchanged"] += 1
                elif self.compare(page, row, a, b):
                    self.expect("openings", fields)
        if any(next(f, "") for f in self.streams.values()):
            raise ValueError("Extra records")

    def vocabulary(self) -> None:
        """Check both counts, the text order and the binary index in every row."""
        table = Table(self.folder, "counts")
        keys = self.old.keys() | self.new.keys()
        if len(keys) != len(table.n):
            raise ValueError("Different number of spellings")
        for i, key in enumerate(sorted(keys)):
            text = f"{key}\t{self.old[key]}\t{self.new[key]}"
            if table.line(i) != text or table.n[i] != self.new[key]:
                raise ValueError((key, table.line(i), text))
        self.counts["vocabulary"] = len(keys)

    def literal(self, name: str) -> None:
        """Compute unique pages for each observed signed word context."""
        table = Table(self.folder, name)
        columns = "X" if name == "literal" else name
        indexes = ["PXLR".index(glyph) for glyph in columns]
        votes: dict[str, set[str]] = defaultdict(set)
        for event in self.events:
            key = "\t".join([*(event[k] for k in indexes), event[-1]])
            votes[key].add(event[0])
        if len(votes) != len(table.n):
            raise ValueError((name, "Number of observations"))
        for i, key in enumerate(sorted(votes)):
            expected = len(votes[key])
            if table.line(i) != f"{key}\t{expected}" or table.n[i] != expected:
                raise ValueError((name, key, expected))
        self.counts[name] = len(votes)


def verify(source: Path, folder: Path) -> Counter[str]:
    """Limit this check to a small source or the development pilot."""
    with ExitStack() as streams:
        check = Check(folder, streams)
        check.process(source)
        check.vocabulary()
        for key in ("literal", "XL", "XR", "XLR", "L", "R", "LR"):
            check.literal(key)
        return check.counts


if __name__ == "__main__":
    pilot = BASE["pilot"]
    for name, n in sorted(verify(pilot / "known.pairs.tsv", pilot).items()):
        print(name, n, sep="\t")
