"""Check the shorter counts, changes and selected replies without any postings."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.literal.audit import HORIZON, Reply, binary, count
from ai.training.prose.literal.check_scores import choices, reply
from ai.training.prose.literal.confirm import tool
from ai.training.prose.literal.repeated import view
from ai.training.prose.literal.sample import LIMIT, read

if TYPE_CHECKING:
    from ai.training.prose.literal.audit import Words
    from ai.training.prose.literal.sample import Reader


@dataclass
class Leaders:
    """All leading replies in source order for one ballot at one ending."""

    ending: Words
    votes: int
    origins: dict[Words, int]
    first: Counter[int]

    def patterns(self) -> set[Words]:
        """Include the original width in the recount as an additional check."""
        if len(self.origins) == 1:
            return set()
        return {
            self.ending[i:] + words
            for words in self.origins
            for i in range(len(self.ending))
        }

    def resolve(self, table: dict[Words, int]) -> tuple[int, int, Words]:
        """Return ordinary Short, Priority and any changed-pair evidence."""
        old = next(iter(self.origins))
        if len(self.origins) == 1:
            return self.origins[old], self.origins[old], ()
        width = len(self.ending)
        scores = {
            w: tuple(table[self.ending[i:] + w] for i in range(width))
            for w in self.origins
        }
        for v in scores.values():
            if v[0] != self.votes or tuple(sorted(v)) != v:
                raise ValueError(("Recount disagrees with leading support", v))
        new = max(scores, key=scores.__getitem__)
        priority = max(scores, key=lambda w: (self.first[w[0]], scores[w]))
        change = ()
        if old != new:
            x, y = scores[old], scores[new]
            j = next(k for k in range(width) if x[k] != y[k])
            change = (width, width - j, x[0], x[j - 1], x[j], y[j], x[-1], y[-1])
        return self.origins[new], self.origins[priority], change


def leaders(
    data: Reader, p: int, posts: tuple[int, ...], r: Reply
) -> tuple[Leaders, Leaders]:
    """Rebuild tied alternatives using physical order and earlier End."""
    t = data.train
    suffix = tuple(data.text[p + 1 - r.width : p + 1])
    values = {
        s: reply(t, s) for s in posts if tuple(t[s + 1 - r.width : s + 1]) == suffix
    }
    first = Counter(w[0] for w in values.values())
    whole = Counter(values.values())
    columns: dict[int, list[int]] = defaultdict(list)
    full: dict[Words, int] = {}
    for q, w in values.items():
        if first[w[0]] == r.first_votes:
            columns[w[0]].append(q)
        if whole[w] == r.votes:
            full.setdefault(w, q)
    short: dict[Words, int] = {
        (x,): count(t, tuple(sites), r.width, r.pages).column
        for x, sites in columns.items()
    }
    if next(iter(short.values())) != r.column or next(iter(full.values())) != r.whole:
        raise ValueError("Missing original ballot leader")
    return Leaders(suffix, r.first_votes, short, first), Leaders(
        suffix, r.votes, full, first
    )


def questions(
    base: Path, split: str, data: Reader, folder: Path, step: int
) -> dict[int, tuple[Leaders, ...]]:
    """Reconstruct all primary evidence on the same sample as sample.py."""
    starts = view(base / "prose" / split / "starts")
    groups: dict[Words, list[tuple[int, int]]] = defaultdict(list)
    for row, start in enumerate(starts[:-1]):
        for i in range(
            (start - row + step - 1) // step * step, starts[row + 1] - row - 3, step
        ):
            p = i + row + 2
            groups[tuple(data.text[p - 2 : p + 1])].append((i, p))
    wanted, found = folder / "triples", folder / "found"
    wanted.write_bytes(array("I", (x for w in groups for x in w)).tobytes())
    subprocess.run(
        [
            tool(folder, "sample"),
            base / "links" / "index" / "text",
            wanted,
            found,
            str(LIMIT),
        ],
        check=True,
    )
    raw = view(found)
    k = 0
    ballots = {}
    for items in groups.values():
        n = raw[k]
        k += 1
        if n > LIMIT:
            continue
        posts = tuple(raw[k : k + n])
        k += n
        pages = {q: data.pages[bisect_right(data.starts, q) - 1] for q in posts}
        if len(set(pages.values())) < 3:
            continue
        for i, p in items:
            data.check(i, p, pages)
            pair = []
            for ledger in (data.one, data.three):
                r = Reply._make(ledger[8 * i : 8 * i + 8])
                pair.extend(leaders(data, p, posts, r))
            ballots[i] = tuple(pair)
    if k != len(raw) or not ballots:
        raise ValueError("Incomplete raw sample")
    return ballots


def frequencies(text: Path, patterns: set[Words], folder: Path) -> dict[Words, int]:
    """Scan for exact training strings including any immediate or earlier End."""
    keys = sorted(patterns)
    stream = array("I")
    for key in keys:
        stream.append(len(key))
        stream.extend(key)
    wanted, found = folder / "strings", folder / "counts"
    wanted.write_bytes(stream.tobytes())
    subprocess.run([tool(folder, "patterns"), text, wanted, found], check=True)
    return dict(zip(keys, binary(found), strict=True))


def rows(file: memoryview[int], n: int, i: int) -> list[Words]:
    """Find every record of a sampled cut in a sparse ledger."""
    numbers = file[::n]
    return [
        tuple(file[j * n : (j + 1) * n])
        for j in range(bisect_left(numbers, i), bisect_right(numbers, i))
    ]


def decide(
    i: int,
    pairs: tuple[Leaders, ...],
    table: dict[Words, int],
    thresholds: tuple[int, int],
) -> tuple[Words, list[Words]]:
    """Derive the six origins and every expected change at this cut."""

    def pages(width: int) -> int:
        three, two = thresholds
        return 3 if width <= three else 2 if width <= two else 1

    answers = []
    expected: list[Words] = []
    for j, ballot in enumerate(pairs):
        raw, priority, change = ballot.resolve(table)
        answers.append((raw, priority))
        if change:
            old = next(iter(ballot.origins.values()))
            expected.append(
                (i, j, old, raw, *change, pages(change[0]), pages(change[1]))
            )
    ranks = tuple(
        v for j in (0, 2) for v in (answers[j + 1][0], answers[j][0], answers[j + 1][1])
    )
    return ranks, expected


@dataclass
class Exports:
    """Read the published origins and reply streams only after the direct counts."""

    ties: memoryview[int]
    evidence: memoryview[int]
    files: dict[str, tuple[str, memoryview[int]]]
    changed: Counter[str] = field(default_factory=Counter)

    @classmethod
    def load(cls, base: Path, split: str, *, pilot: bool) -> Exports:
        """Keep the two selected replies exclusive to the large corpus."""
        target = base / "prose" / "literal"
        rules = {"short_next": "short_one_col", "short_six": "short_one"}
        if not pilot:
            rules.update(strong_next="extra_short_col", strong_six="short_one")
        return cls(
            view(target / f"{split}.ties"),
            view(target / f"{split}.changes"),
            {
                name: (rule, view(target / f"{split}.{name}"))
                for name, rule in rules.items()
            },
        )

    def check_replies(
        self, train: memoryview[int], i: int, a: Reply, decisions: dict[str, int]
    ) -> None:
        """Test both the presence and absence of sparse exchange records."""
        for name, (rule, file) in self.files.items():
            before = a.column if name.endswith("next") else a.whole
            old_words = reply(train, before)
            new_words = reply(train, decisions[rule])
            records = rows(file, 7, i)
            padded = (i, *new_words, *([0] * (HORIZON - len(new_words))))
            if records != ([] if old_words == new_words else [padded]):
                raise ValueError(("Incorrect selected reply", i, name))
            self.changed[name] += len(records)

    def check(
        self, data: Reader, i: int, pairs: tuple[Leaders, ...], table: dict[Words, int]
    ) -> int:
        """Verify shorter orders and changed-pair counts against the full scan."""
        a = Reply._make(data.one[i * 8 : i * 8 + 8])
        b = Reply._make(data.three[i * 8 : i * 8 + 8])
        extra = tuple(data.extra[i * 10 : i * 10 + 10])
        ranks, expected = decide(i, pairs, table, (b.width, extra[4]))
        if rows(self.evidence, 14, i) != expected:
            raise ValueError(("Incorrect changed pair", i))
        if ranks != tuple(self.ties[i * 6 : i * 6 + 6]):
            raise ValueError(("Incorrect tie decision", i))
        self.check_replies(data.train, i, a, choices(a, b, extra, ranks))
        return len(expected)


def run(base: Path, split: str, *, pilot: bool) -> None:
    """Rebuild all evidence before inspecting the shorter decisions."""
    data = read(base, split)
    with tempfile.TemporaryDirectory(dir=base / "prose" / "literal") as temp:
        folder = Path(temp)
        ballots = questions(base, split, data, folder, 17 if pilot else 4099)
        patterns = set()
        for pair in ballots.values():
            for ballot in pair:
                patterns.update(ballot.patterns())
        table = frequencies(base / "links" / "index" / "text", patterns, folder)
    exports = Exports.load(base, split, pilot=pilot)
    changes = sum(
        exports.check(data, i, pair, table) for i, pair in sorted(ballots.items())
    )
    tied = sum(len(z.origins) > 1 for pair in ballots.values() for z in pair)
    print(
        split,
        len(ballots),
        "cuts",
        tied,
        "tied ballots",
        len(table),
        "distinct strings",
        changes,
        "changed pairs",
        dict(exports.changed),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split, pilot=args.pilot)
