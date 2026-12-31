"""Check every saved witness and replay searches on the pilot without the catalog."""

from __future__ import annotations

import argparse
from array import array
from collections import Counter
from functools import cache
from typing import TYPE_CHECKING

from ai.training.prose.combined.checks.report import rows
from ai.training.prose.free.sources.records import Book
from ai.training.prose.free.sources.run import SCRATCH
from ai.training.prose.literal.audit import Direct
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from ai.training.prose.free.reading.material import Words
    from ai.training.prose.free.sources.records import Match


def witness(
    text: memoryview[int], bounds: tuple[int, int], query: Words, m: Match
) -> None:
    """Use the absolute site directly, restricting article witnesses to supplied text."""
    if not m.width:
        if m.site:
            raise ValueError("Site without a match")
        return
    i, j = m.site - m.width + 1, m.site + 1
    if not (bounds[0] <= i < j <= bounds[1]) or tuple(text[i:j]) != query[-m.width :]:
        raise ValueError(("Invalid witness", bounds, query, m))


def widest(test: Callable[[Words], bool], query: Words, width: int) -> None:
    """Require the claimed length to occur and disallow any longer match."""
    if width and not test(query[-width:]):
        raise ValueError(("Absent suffix", query, width))
    if width < len(query) and test(query[-width - 1 :]):
        raise ValueError(("Longer suffix", query, width))


def local(data: bytes, text: Words, m: Match, *, boundary: bool) -> None:
    """Search the supplied range directly at every aligned byte offset."""

    def present(key: Words) -> bool:
        pattern = array("I", key).tobytes()
        i = data.find(pattern)
        while i >= 0 and i % 4:
            i = data.find(pattern, i + 1)
        return i >= 0

    widest(present, text, m.width)
    if boundary:
        widest(lambda suffix: present((*suffix, 0)), text, m.terminal)


def reconcile(folder: Path, outcomes: Path) -> None:
    """Compare independent free-writer counts and reconcile first departures."""

    def all_counts(name: str) -> dict[tuple[str, str], Counter[str]]:
        result = {}
        for r in rows(folder / (name + ".tsv")):
            if r.pop("scope", "all") == "all":
                key = (r.pop("group"), r.pop("method"))
                result[key] = Counter({k: int(v) for k, v in r.items()})
        return result

    bodies, windows = all_counts("passages"), all_counts("windows")
    ends, routes = all_counts("ends"), all_counts("routes")
    departures: Counter[tuple[str, str, str]] = Counter()
    for r in rows(folder / "departures.tsv"):
        departures[(r["group"], r["method"], r["event"])] += int(r["n"])
    for ref in rows(outcomes):
        if ref["scope"] != "all":
            continue
        key = (ref["sample"], ref["method"])
        c, w, e, a = bodies.pop(key), windows[key], ends[key], routes[key]
        check = {
            "n": c["n"],
            "words": c["words"],
            "end": e["n"],
            "wrote6": w["n"],
            "possible_sixes": w["windows"],
            "copied_sixes": w["article"],
        }
        if any(int(ref[k]) != v for k, v in check.items()):
            raise ValueError(("Independent scores disagree", key, ref, check))
        if (
            c["outside"] + c["train"] + c["article"] - c["both"] != c["bodies"]
            or c["outside"]
            != sum(c[k] for k in ("two", "three", "four_plus", "unavailable"))
            or a["n"] != c["bodies"]
            or a["outside"] != c["outside"]
            or w["windows"] != w["seen"] + w["echo_only"] + w["fresh"]
        ):
            raise ValueError(("Inconsistent partitions", key))
        if key[1] != "author":
            losses = {
                "lost_width": c["supported"] - c["retained"],
                "lost_at_end": e["retained"] - e["retained_end"],
                "left_train": c["bodies"] - c["train"],
                "left_all": c["outside"],
            }
            if any(departures[(*key, k)] != v for k, v in losses.items()):
                raise ValueError(("Departures disagree with memberships", key))
    if bodies:
        raise ValueError("Missing comparison outcomes")
    print("Matched independently computed outcomes")


def run(split: str, *, pilot: bool) -> None:
    """Verify training negatives by direct postings only on the smaller corpus."""
    if pilot and split != "dev":
        raise ValueError("Only dev for the pilot")
    b = Book(home(pilot=pilot), split, pilot=pilot)
    direct = Direct.prepare(b.base) if pilot else None

    @cache
    def terminal(key: Words) -> bool:
        if direct is None:
            raise ValueError("Direct search requires pilot data")
        return any(direct.text[p + 1] == 0 for p in direct.search(key))

    counts: Counter[str] = Counter()
    for panel, drafts in b.traces(SCRATCH / ("pilot" if pilot else split)):
        q = panel.opening
        first, begin, cut = b.start(q), b.starts[q.row], b.cut(q)
        earlier, prefix = b.words[first:begin], b.words[begin:cut]
        counted = set()
        for t in drafts.values():
            body = t.answer.words
            if body in counted:
                continue
            counted.add(body)
            counts["sequences"] += 1
            for k, r in enumerate(t.rows):
                path = body[:k]
                full = tuple(prefix) + path
                witness(b.training, (2, len(b.training)), full, r.train)
                witness(b.words, (first, begin), path, r.earlier)
                witness(b.words, (begin, cut), path, r.prefix)
                counts["prefixes"] += 1
                counts["sites"] += sum(bool(m.site) for m in r)
                if direct is not None:
                    widest(lambda s: bool(direct.search(s)), full, r.train.width)
                    widest(terminal, full, r.train.terminal)
                    local(earlier.tobytes(), path, r.earlier, boundary=True)
                    local(prefix.tobytes(), path, r.prefix, boundary=False)
    print("pilot" if pilot else split, dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument(
        "--outcomes", action="store_true", help="also compare with free.score"
    )
    args = parser.parse_args()
    run(args.split, pilot=args.pilot)
    if args.outcomes:
        destination = home(pilot=args.pilot) / "prose" / "free" / args.split
        reconcile(
            SCRATCH / ("pilot" if args.pilot else args.split),
            destination / "outcomes.tsv",
        )
