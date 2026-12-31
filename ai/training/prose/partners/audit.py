"""Check witnesses, the core eligibility tests, and every ballot on chosen cuts."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.partners.frames import Row, frames, supported
from ai.training.prose.partners.ledger import METHODS
from ai.training.prose.partners.reader import Reader
from ai.training.prose.partners.records import (
    LEDGER,
    MISSING,
    Followers,
    Winner,
    integers,
    panels,
)

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.records import Donor, Panel


def priority(position: int) -> int:
    """Reproduce the order used only to reduce the reservoir."""
    mask = 2**64 - 1
    u = position + 0x243F6A8885A308D3
    u = ((u ^ (u >> 30)) * 0xBF58476D1CE4E5B9) & mask
    u = ((u ^ (u >> 27)) * 0x94D049BB133111EB) & mask
    return u ^ (u >> 31)


def ballot(p: Panel, sites: list[int], counts: Counter[int] | None) -> Winner:
    """Recount a ballot from its marked sites in their original training order."""
    if not sites:
        return Winner(0, 0, 0, 0, 0, 0, 0, 0)

    def decide(at: int) -> tuple[list[int], bool]:
        groups: dict[Words | int, list[int]] = {}
        for i in live:
            w = p.donors[i].words
            groups.setdefault(w[at] if at < 6 else w, []).append(i)
        scores = [
            len(g) * (counts[p.donors[g[0]].words[0]] if counts else 1)
            for g in groups.values()
        ]
        best = max(scores)
        return list(groups.values())[scores.index(best)], scores.count(best) > 1

    live = sites
    full, tie = decide(6)
    flags = int(tie)
    first = sites
    for at in range(6):
        live, tie = decide(at)
        if at == 0:
            first = live
        if tie:
            flags |= 2 if at else 6
        if not p.donors[live[0]].words[at]:
            break
    return Winner(
        full[0] + 1,
        live[0] + 1,
        len(sites),
        len(first),
        len({p.donors[i].page for i in first}),
        len({p.donors[i].y for i in first}),
        len(full),
        flags,
    )


class Audit:
    """Check support against the raw paragraph offsets and training positions."""

    def __init__(self, base: Path, split: str, cap: int) -> None:
        """Load only unlabelled word, article and position tables."""
        train = base / "links" / "index"
        work = base / "prose" / "partners"
        self.text = integers(train / "text")
        self.starts = integers(train / "starts")
        self.pages = integers(base / "prose" / "train" / "pages")
        self.counts = integers(train / "counts")
        self.positions = integers(train / "positions")
        self.followers = Followers(work)
        self.offsets = integers(work / "profiles.starts")
        self.profiles = integers(work / "profiles")
        self.sizes = integers(work / "profiles.pages")
        self.query = integers(base / "prose" / split / "text")
        self.query_starts = [
            v - i - 2 for i, v in enumerate(integers(base / "prose" / split / "starts"))
        ]
        self.cap = cap
        self.cache: dict[tuple[int, int], list[Row]] = {}

    def page(self, p: int) -> int:
        """Find the original article without consulting the donor table."""
        return self.pages[bisect_right(self.starts, p) - 1]

    def ending(self, p: int) -> Words:
        """Recover the words after a training position up to the first End."""
        if not p:
            return MISSING
        out: list[int] = []
        for x in self.text[p + 1 : p + 7]:
            if not x:
                break
            out.append(x)
        return (*out, *((0,) * (6 - len(out))))

    def extract(self, word: int, side: int) -> list[Row]:
        """Validate sampled positions and group the raw surroundings by row."""
        if (word, side) in self.cache:
            return self.cache[(word, side)]
        pos = self.offsets[word] + side * self.offsets[-1]
        n = min(32, self.sizes[2 * word + side])
        out: list[Row] = []
        pages: set[int] = set()
        indices = list(range(5 * pos, 5 * (pos + n), 5))
        if n > self.cap:
            indices.sort(key=lambda i: priority(self.profiles[i]))
            indices = sorted(indices[: self.cap])
        for k in indices:
            p, left, left2, right, right2 = self.profiles[k : k + 5]
            page = self.page(p)
            if page in pages or page % 2 != side or self.text[p] != word:
                raise ValueError(f"Inconsistent page sample at position {p}")
            pages.add(page)
            a, b = self.text[p - 1], self.text[p + 1]
            prev = self.text[p - 2] if a else 0
            post = self.text[p + 2] if b else 0
            if (a, prev, b, post) != (left, left2, right, right2):
                raise ValueError(f"Inconsistent sample context at position {p}")
            out.append(Row((a, prev) if a else (0,), (b, post) if b else (0,)))
        self.cache[(word, side)] = out
        return out

    def eligible(self, p: Panel, d: Donor, *, known: bool) -> set[str]:
        """Reconstruct both stages of new-pair transfer with explicit frames."""
        result = set() if not d.y else {"any"}
        side = 1 - d.page % 2
        x, y = (
            [r for r in self.extract(w, side) if r.left[0] != p.left]
            for w in (p.x, d.y)
        )
        if min(len(x), len(y)) < 2:
            return result
        result.update(("pool", "known" if known else "new"))
        f, g = d.words[:2]
        a = frames(x)
        same, twice = supported(a, frames(y))
        if same:
            result.update(("across", "role_known" if known else "new_across"))
        if twice:
            result.update(("repeated", "repeated_known" if known else "new_repeated"))
        reverse, twice_reverse = supported(a, frames(y, flip=True))
        if reverse:
            result.add("mirror")
        if twice_reverse:
            result.add("twice_mirror")
        if f and any(r.right[1:] == (g,) for r in x):
            result.add("second")
            if not known:
                result.add("new_second")
        if not known:
            result.update(self.reciprocal(p, d, x, twice=twice))
        return result

    def reciprocal(self, p: Panel, d: Donor, x: list[Row], *, twice: bool) -> set[str]:
        """Test the proposed follower and actual alternatives away from x and y."""
        result: set[str] = set()
        side = 1 - d.page % 2
        f = d.words[0]

        def other(word: int) -> list[Row]:
            return [r for r in self.extract(word, side) if r.left[0] not in {p.x, d.y}]

        after = other(f)
        if len(after) < 2:
            return result
        anchor = frames(after)
        for z in {r.right[0] for r in x} - {0, f}:
            alternative = other(z)
            if len(alternative) < 2:
                continue
            result.add("admitted")
            if twice:
                result.add("admitted_twice")
            if supported(anchor, frames(alternative))[1]:
                result.add("follow")
                if twice:
                    result.add("reciprocal")
            if supported(anchor, frames(alternative, flip=True))[1]:
                result.add("follow_mirror")
                if twice:
                    result.add("reciprocal_mirror")
            if {"follow", "follow_mirror"} <= result:
                break
        return result

    def validate(self, p: Panel) -> Counter[int]:
        """Check opening, predecessor, donor alignment and all actual x followers."""
        row = bisect_right(self.query_starts, p.number) - 1
        pos = p.number + row + 2
        prefix = self.query[pos - p.width : pos]
        if self.query[pos] != p.x or p.left != prefix[-1] or 0 in prefix:
            raise ValueError("Bad opening or predecessor")
        pages: set[int] = set()
        for d in p.donors:
            site = d.position
            if (
                d.y == p.x
                or d.page != self.page(site - 1)
                or self.text[site] != d.y
                or self.text[site - p.width : site] != prefix
                or d.words != (self.ending(site) if d.y else (0,) * 6)
            ):
                raise ValueError(f"Bad donor {site} on cut {p.number}")
            pages.add(d.page)
        if len(pages) < 3:
            raise ValueError("Not enough distinct articles")
        origins = (p.one.whole, p.one.column, p.three.whole, p.three.column)
        if p.direct != tuple(self.ending(c) for c in origins):
            raise ValueError("Inconsistent literal comparison")
        sites = self.positions[self.counts[p.x] : self.counts[p.x + 1]]
        pair = any(self.text[s - 1] == p.left for s in sites)
        if not 4 <= len(sites) < 4096 or pair != (p.one.width == 2):
            raise ValueError("Unexpected x support")
        counts = Counter(self.text[s + 1] for s in sites)
        start, end = self.followers.starts[p.x : p.x + 2]
        if counts != Counter(self.followers.words[start:end]):
            raise ValueError("Incomplete +1 position table")
        return counts

    def check(self, p: Panel) -> None:
        """Recount every ballot and independently validate core rule memberships."""
        self.cache.clear()
        counts = self.validate(p)
        expected = [self.eligible(p, d, known=d.words[0] in counts) for d in p.donors]
        sizes: dict[str, Counter[int]] = {}
        for bit, (name, winner) in enumerate(p.votes.items()):
            sites = [i for i, mask in enumerate(p.members) if mask & (1 << bit)]
            sizes[name] = Counter(p.donors[i].page % 2 for i in sites)
            base = name.removeprefix("even_").removeprefix("odd_")
            base = {"product": "known", "product_repeated": "repeated_known"}.get(
                base, base
            )
            if base in CORE:
                ids = [
                    j
                    for j, names in enumerate(expected)
                    if base in names and same_half(name, p.donors[j].page)
                ]
                if sites != ids:
                    raise ValueError(f"Voter mismatch for {name} on cut {p.number}")
            weighted = counts if "product" in name else None
            if ballot(p, sites, weighted) != winner:
                raise ValueError(f"Decision mismatch for {name} on cut {p.number}")
        for method, first, other in [
            ("across", "first_k", "amount_k"),
            ("repeated", "first_twice", "amount_twice"),
            ("reciprocal", "pair_first", "pair_common"),
            ("product_repeated", "product_first", "product_amount"),
        ]:
            if sizes[method] != sizes[first] or sizes[method] != sizes[other]:
                raise ValueError(f"Mismatched support for {method}")


def same_half(name: str, page: int) -> bool:
    """Check one-direction ballots against the donor's article ordinal."""
    if name.startswith("even_"):
        return page % 2 == 0
    if name.startswith("odd_"):
        return page % 2 == 1
    return True


CORE = frozenset(
    [
        "any",
        "pool",
        "known",
        "new",
        "across",
        "role_known",
        "new_across",
        "repeated",
        "repeated_known",
        "new_repeated",
        "mirror",
        "twice_mirror",
        "second",
        "new_second",
        "admitted",
        "admitted_twice",
        "follow",
        "reciprocal",
        "follow_mirror",
        "reciprocal_mirror",
    ]
)


def run(base: Path, split: str, stride: int, cap: int) -> None:
    """Audit every stride-th retained opening, starting with the first."""
    audit = Audit(base, split, cap)
    checked = witnesses = 0
    for i, p in enumerate(panels(base / "prose" / "partners", split, cap)):
        if i % stride == 0:
            audit.check(p)
            checked += 1
            witnesses += len(p.donors)
    print(f"Verified {checked} openings and {witnesses} donor sites")


def replay_reader(base: Path, split: str, stride: int) -> None:
    """Test the isolated reader at all sampled cuts, including unsupported ones."""
    work = base / "prose" / "partners"
    expected: dict[int, dict[str, Words]] = {}
    wanted: set[int] = set()
    for name in METHODS:
        data = (work / f"{split}.{name}").read_bytes()
        n = len(data) // LEDGER.size
        if n:
            for i in range(16):
                offset = (i * (n - 1) // 15) * LEDGER.size
                wanted.add(LEDGER.unpack_from(data, offset)[0])
        for rec in LEDGER.iter_unpack(data):
            expected.setdefault(rec[0], {})[name] = rec[1:]
    reader = Reader(base)
    text = integers(base / "prose" / split / "text")
    rows = integers(base / "prose" / split / "starts")
    cuts = [p - i - 2 for i, p in enumerate(rows)]
    wanted.update(range(0, cuts[-1], stride))
    positives: Counter[str] = Counter()
    for cut in sorted(wanted):
        row = bisect_right(cuts, cut) - 1
        actual = reader.proposals(text[rows[row] : cut + row + 3])
        if actual != expected.get(cut, {}):
            raise ValueError(f"Direct reading differs on cut {cut}")
        positives.update(actual.keys())
    print(f"Verified {len(wanted)} reader openings with {dict(positives)} changes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--cap", type=int, default=32)
    parser.add_argument("--stride", type=int)
    parser.add_argument("--reader", action="store_true")
    args = parser.parse_args()
    base = ROOT / "prose" / "pilot" if args.pilot else ROOT
    if args.reader:
        replay_reader(base, args.split, args.stride or (1 if args.pilot else 32768))
    else:
        run(base, args.split, args.stride or (1 if args.pilot else 4096), args.cap)
