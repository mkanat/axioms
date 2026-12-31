"""Verify the seven return decisions on requests sampled without looking at replies."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.returns.checks.direct import (
    DECISION,
    PAIR,
    RULES,
    Pair,
    Site,
    Vocabulary,
    ballot,
    decisions,
    find,
    select,
)
from ai.training.prose.returns.checks.grouping import ledger, verify
from ai.training.prose.returns.checks.preflight import (
    BASES,
    classes,
    mapped,
    source_rows,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.returns.checks.direct import Words

DIVISORS = {"pilot": 1, "introductions": 29, "full": 257}
BLOCK = 1 << 32
PW = PAIR.size // 4
RW = DECISION.size // 4


def request_check(base: Path, split: str) -> None:
    """Read raw openings in order, verifying every unfamiliar ID on first use."""
    index = base / "links" / "index"
    target = base / "prose" / split
    with (index / "words").open(encoding="utf-8") as f:
        names = [s.rstrip("\n") for s in f]
    old = len(names)
    with (target / "new").open(encoding="utf-8") as f:
        additions = [s.rstrip("\n") for s in f]
    unseen = set(additions)
    if len(unseen) != len(additions) or unseen.intersection(names):
        raise ValueError("Non-unique new spellings")
    names.extend(additions)
    if (target / "letters").read_bytes() != bytes(name.isalpha() for name in names):
        raise ValueError("Alphabet mismatch")
    first = old
    for a, row, ids in source_rows(base, split, mapped(target / "starts")):
        for offset, (s, w) in enumerate(zip(row, ids, strict=True)):
            if w > first or names[w] != s:
                raise ValueError(("Invalid ID", a + offset))
            first += int(w == first)
    if first != len(names):
        raise ValueError("Unused spelling after last row")


class Request(NamedTuple):
    """One prefix and addresses in the ordered comparison streams."""

    number: int
    choice: Words
    origins: Words
    low: int
    high: int
    output: int


class Tables:
    """Production records. No held-out outcomes are opened."""

    def __init__(self, base: Path, split: str, kind: str) -> None:
        """Open the compact literal witnesses, all pairs and every corresponding reply."""
        root = base / "prose"
        literal = root / "literal"
        folder = root / "returns"
        stem = f"{split}.{kind}"
        self.choice = mapped(literal / stem)
        self.sites = mapped(literal / f"{stem}.witnesses")
        self.pairs = mapped(folder / f"{stem}.pairs")
        self.votes = {r: mapped(folder / f"{stem}.{r}") for r in RULES}
        if len(self.pairs) % PW or len(self.choice) % 8:
            raise ValueError("Incomplete pair or literal record")

    def requests(self, divisor: int) -> Iterator[Request]:
        """Visit every address in order and take a fixed fraction for a full recount."""
        if divisor < 1:
            raise ValueError("Require positive divisor")
        at = offset = nr = 0
        ceiling = BLOCK // divisor
        for i in range(len(self.choice) // 8):
            width = self.choice[i * 8]
            n = self.choice[i * 8 + 1]
            if width < 3 or n > 256:
                continue
            start = at
            while at < len(self.pairs) and self.pairs[at] == i:
                at += PW
            if (i * 2654435761) % BLOCK < ceiling:
                yield Request(
                    i,
                    tuple(self.choice[i * 8 : i * 8 + 8]),
                    tuple(self.sites[offset : offset + n]),
                    start,
                    at,
                    nr,
                )
            offset += n
            if start != at:
                if any(table[nr * RW] != i for table in self.votes.values()):
                    raise ValueError(("Wrong reply group", i))
                nr += 1
        if (
            at != len(self.pairs)
            or offset != len(self.sites)
            or any(len(table) != nr * RW for table in self.votes.values())
        ):
            raise ValueError("Unconsumed pair, site or reply records")

    def compare(
        self,
        query: Request,
        prompt: Words,
        sites: list[Site],
        offers: dict[int, list[Pair]],
    ) -> None:
        """Compare multisets before checking all result bytes in order."""
        emitted = sorted(
            Pair._make(PAIR.unpack_from(self.pairs, j * 4))
            for j in range(query.low, query.high, PW)
        )
        expected = sorted(chain.from_iterable(offers.values()))
        if emitted != expected:
            raise ValueError(
                (
                    "Pair disagreement",
                    query.number,
                    Counter(expected) - Counter(emitted),
                    Counter(emitted) - Counter(expected),
                )
            )
        if not offers:
            return
        for rule, result in decisions(sites, offers, prompt).items():
            a = query.output * RW
            saved = self.votes[rule][a : a + RW].tobytes()
            if saved != result.pack():
                raise ValueError(
                    (
                        "Vote mismatch",
                        query.number,
                        rule,
                        DECISION.unpack(saved),
                        result,
                    )
                )


class Text:
    """Read the independently decoded training text at a list of literal origins."""

    def __init__(self, base: Path, split: str) -> None:
        """Use positions and spellings without the writer's repeat index or links."""
        src = base / "links" / "index"
        dest = base / "prose" / split
        self.words = mapped(src / "text", sequential=False)
        self.rows = mapped(src / "starts", sequential=False)
        self.prompt_words = mapped(dest / "text")
        self.cuts = [a - r - 2 for r, a in enumerate(mapped(dest / "starts"))]
        pages = base / "prose" / "train" / "pages"
        self.pages = (
            mapped(pages, sequential=False)
            if pages.exists()
            else range(len(self.rows) - 1)
        )
        if len(self.pages) + 1 != len(self.rows):
            raise ValueError("Wrong number of training paragraphs")
        alpha = (dest / "letters").read_bytes()
        self.vocab = Vocabulary(alpha, classes(mapped(src / "counts"), alpha))

    def prefix(self, i: int) -> Words:
        """Give the verifier exactly the visible Masses, separated from the next token."""
        r = bisect_right(self.cuts, i) - 1
        return tuple(self.prompt_words[self.cuts[r] + r + 2 : i + r + 3])

    def sites(self, q: Request, prompt: Words, minimum: int) -> list[Site]:
        """Read complete paragraphs including up to ten words after the shared suffix."""
        width = q.choice[0]
        if (
            width > len(prompt)
            or q.origins != tuple(sorted(set(q.origins)))
            or len(q.origins) != q.choice[1]
        ):
            raise ValueError(("Invalid origins", q.number))
        pages: set[int] = set()
        longer: set[int] = set()
        selected: list[Site] = []
        for p in q.origins:
            r = bisect_right(self.rows, p) - 1
            a, b, c = self.rows[r], p + 1 - width, self.rows[r + 1] - 1
            if a > b or p >= c or tuple(self.words[b : p + 1]) != prompt[-width:]:
                raise ValueError(("Mismatch at origin", q.number, p))
            pages.add(self.pages[r])
            if (
                width < len(prompt)
                and b > a
                and self.words[b - 1] == prompt[-width - 1]
            ):
                longer.add(self.pages[r])
            prior = tuple(self.words[a:b])
            following = tuple(self.words[p + 1 : min(c, p + 11)])
            selected.append(Site(q.number, p, prior, following, a))
        if len(pages) != q.choice[2] or len(pages) < minimum or len(longer) >= minimum:
            raise ValueError(("Support or maximal width mismatch", q.number))
        return selected


def compare_literal(q: Request, sites: list[Site]) -> None:
    """Check physical tie order and both ballot paths before testing any moves."""
    raw = [ballot(d, [], "joined") for d in sites]
    whole, n, left = select(raw, columns=False, marked=False)
    column, _, right = select(raw, columns=True, marked=False)
    first = Counter(b.plain[0] for b in raw)
    first_n = max(first.values())
    first_tied = sum(x == first_n for x in first.values()) > 1
    flags = int(left) + 2 * int(right) + 4 * int(first_tied)
    observed = (whole.pair.origin, n, column.pair.origin, first_n, flags)
    if q.choice[3:] != observed:
        raise ValueError(
            ("Literal decision mismatch", q.number, q.choice[3:], observed)
        )


@dataclass
class Report:
    """Recounted requests with compact witnesses in the fixed sample."""

    openings: int = 0
    sites: int = 0
    above_signed_limit: int = 0
    matched_sites: int = 0
    nominated: int = 0
    pairs: int = 0
    identities: int = 0
    last: int = 0
    short: int = 0
    outcomes: int = 0

    def record(self, sites: list[Site], offers: dict[int, list[Pair]]) -> None:
        """Track both positive and negative trials."""
        self.openings += 1
        self.sites += len(sites)
        self.above_signed_limit += sum(d.origin >= BLOCK // 2 for d in sites)
        self.matched_sites += len(offers)
        self.nominated += bool(offers)
        self.outcomes += len(RULES) * int(bool(offers))
        for pair in chain.from_iterable(offers.values()):
            self.pairs += 1
            self.identities += bool(pair.flags & 4)
            self.last += pair.h == 5
            self.short += pair.h + pair.w > 6


def audit(
    text: Text,
    tables: Tables,
    minimum: int,
    divisor: int,
    grouped: memoryview[int] | None = None,
) -> Report:
    """Reconstruct by earlier word occurrences without reading the author's next word."""
    if len(tables.choice) != 8 * text.cuts[-1]:
        raise ValueError("Unexpected number of requests")
    report = Report()
    for q in tables.requests(divisor):
        prompt = text.prefix(q.number)
        sites = text.sites(q, prompt, minimum)
        compare_literal(q, sites)
        offers: dict[int, list[Pair]] = {}
        for d in sites:
            matches = list(find(text.vocab, prompt[: -q.choice[0]], d))
            if matches:
                offers[d.origin] = matches
        tables.compare(q, prompt, sites, offers)
        if grouped is not None and offers:
            p = q.output * 121
            verify(grouped[p : p + 121], sites, offers, prompt)
        report.record(sites, offers)
    return report


def run(data: str, split: str, divisor: int, *, controls: bool) -> None:
    """Recount both literal comparisons after validating all visible IDs."""
    base = BASES[data]
    request_check(base, split)
    text = Text(base, split)
    for kind, minimum in (("one", 1), ("three", 3)):
        tables = Tables(base, split, kind)
        grouped = mapped(ledger(data, split)) if controls and kind == "one" else None
        if grouped is not None and len(grouped) * RW != len(tables.votes["all"]) * 121:
            raise ValueError("Unexpected grouping count")
        report = audit(text, tables, minimum, divisor, grouped)
        print(data, split, kind, divisor, text.cuts[-1], report, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", choices=BASES.keys())
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--divisor", type=int)
    parser.add_argument("--controls", action="store_true")
    args = parser.parse_args()
    if args.split == "test" and args.data != "full":
        parser.error("The pilot and introduction passes use only development")
    run(
        args.data,
        args.split,
        DIVISORS[args.data] if args.divisor is None else args.divisor,
        controls=args.controls,
    )
