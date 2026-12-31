"""Show all supporters of the grouped replies, with the hidden ending withheld."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.returns.checks.direct import ballot, find
from ai.training.prose.returns.checks.grouping import METHODS, ledger, option, verify
from ai.training.prose.returns.checks.measure import labels
from ai.training.prose.returns.checks.preflight import BASES, mapped
from ai.training.prose.returns.checks.replay import PW, Request, Tables, Text

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.returns.checks.direct import Ballot, Words
    from ai.training.prose.returns.checks.grouping import Option

KEYS = (
    "first marked",
    "any marked",
    "tie",
    "identical",
    "clipped",
    "would change donor",
    "mixed output",
    "all marked",
    "ambiguous",
)


def names(base: Path, split: str, ids: set[int]) -> dict[int, str]:
    """Read only the spellings required for display."""
    table = {}
    with (
        (base / "links" / "index" / "words").open(encoding="utf-8") as known,
        (base / "prose" / split / "new").open(encoding="utf-8") as new,
    ):
        for k, w in enumerate(chain(known, new)):
            if k in ids:
                table[k] = w.rstrip("\n") if k else "<End>"
                if len(table) == len(ids):
                    return table
    raise ValueError("Unknown ID")


def display(words: Words, ids: dict[int, str]) -> str:
    """Restore spelling only as far as any observed End."""
    kept = words[: words.index(0) + 1] if 0 in words else words
    return " ".join(ids[x] for x in kept)


def locate(t: Tables, table: memoryview[int], number: int) -> Request:
    """Calculate a single query address from the physical ordering of the ledgers."""
    addresses = table[::121]
    idx = bisect_left(addresses, number)
    if idx >= len(addresses) or addresses[idx] != number:
        raise ValueError("No eligible pair at this request")
    counts = zip(t.choice[: 8 * number : 8], t.choice[1 : 8 * number : 8], strict=True)
    offset = sum(n for width, n in counts if width >= 3 and n <= 256)
    choice = tuple(t.choice[8 * number : 8 * number + 8])
    found = t.pairs[::PW]
    return Request(
        number,
        choice,
        tuple(t.sites[offset : offset + choice[1]]),
        bisect_left(found, number) * PW,
        bisect_right(found, number) * PW,
        idx,
    )


def checked(
    t: Tables, text: Text, q: Request, prompt: Words, row: memoryview[int]
) -> dict[int, Ballot]:
    """Check source pairs and ballots from the two pieces of visible text."""
    sites = text.sites(q, prompt, 1)
    offers = {}
    for s in sites:
        pairs = list(find(text.vocab, prompt[: -q.choice[0]], s))
        if pairs:
            offers[s.origin] = pairs
    t.compare(q, prompt, sites, offers)
    verify(row, sites, offers, prompt)
    return {s.origin: ballot(s, offers.get(s.origin, []), "joined") for s in sites}


class Witness(NamedTuple):
    """The selected training position and both spellings of its exchange."""

    origin: int
    row: int
    offset: int
    x: Words
    y: Words
    h: int

    def show(self, ids: dict[int, str]) -> None:
        """Display the selected training origin and any proposed exchange."""
        print("origin", self.origin, "train row", self.row, "last matched", self.offset)
        if self.x:
            print(
                "   +",
                self.h + 1,
                "replace",
                display(self.y, ids),
                "with",
                display(self.x, ids),
            )


def first(b: Ballot, text: Text, prompt: Words) -> Witness:
    """Locate the highest-ranked placement and its earlier phrases."""
    a = b.pair
    row = bisect_right(text.rows, a.origin) - 1
    return Witness(
        a.origin,
        row,
        a.origin - text.rows[row],
        prompt[a.x : a.x + a.w],
        tuple(text.words[a.y : a.y + a.v]),
        a.h,
    )


def pattern(o: Option, rule: str) -> str:
    """Identify exactly which columns of each vote were marked for transfer."""
    key = o.key if rule in {"literal", "identity"} else o.source.key
    return "".join("X" if x < 0 else "-" if x == 0 else "." for x in key)


def support(rows: dict[int, Ballot], rule: str, prompt: Words, p: int) -> Counter[str]:
    """Recover all votes for the winning key even when fallback suppressed it."""
    votes = [option(row, prompt, rule) for row in rows.values()]
    chosen = option(rows[p], prompt, rule)
    return Counter(pattern(b, rule) for b in votes if b.key == chosen.key)


def show(
    rows: dict[int, Ballot],
    record: Words,
    prompt: Words,
    ids: dict[int, str],
) -> None:
    """Render final output and raw vote, showing winning contributors separately."""
    alternatives = labels(record)
    for k, rule in enumerate(METHODS):
        p, n, flags = record[9 * k : 9 * k + 3]
        patterns = support(rows, rule, prompt, p)
        if patterns.total() != n:
            raise ValueError(("Missing contributor", rule, n, patterns))
        notes = ", ".join(s for j, s in enumerate(KEYS) if flags & (1 << j))
        print(rule, p, n, "votes", display(alternatives[rule], ids), notes)
        if rule != "literal" and alternatives[rule] != alternatives["raw_" + rule]:
            print("    before fallback", display(alternatives["raw_" + rule], ids))
        print(
            "    supporters",
            " ".join(f"{mask}={count}" for mask, count in patterns.most_common()),
        )


def trace(data: str, split: str, number: int, *, columns: bool) -> None:
    """Show the original winner, transfer eligibility and each actual output."""
    base = BASES[data]
    table = mapped(ledger(data, split))
    t = Tables(base, split, "one")
    q = locate(t, table, number)
    text = Text(base, split)
    prompt = text.prefix(number)
    row = table[121 * q.output : 121 * (q.output + 1)]
    rows = checked(t, text, q, prompt, row)
    record = tuple(row[61:] if columns else row[1:61])
    voters = {p: first(rows[p], text, prompt) for p in record[:54:9]}
    tokens = set(
        chain(
            prompt, *labels(record).values(), *((*s.x, *s.y) for s in voters.values())
        )
    )
    ids = names(base, split, tokens)
    r = bisect_right(text.cuts, number) - 1
    print("row", r, "cut", len(prompt), "last visible", display(prompt[-15:], ids))
    for s in voters.values():
        s.show(ids)
    show(rows, record, prompt, ids)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", choices=BASES.keys())
    parser.add_argument("number", type=int)
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--columns", action="store_true")
    args = parser.parse_args()
    trace(args.data, args.split, args.number, columns=args.columns)
