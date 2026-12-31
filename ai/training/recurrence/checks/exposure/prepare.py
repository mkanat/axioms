"""Rebuild every exposure request independently of the primary lookup code."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = Path("tmp/symbols")
SOURCE = ROOT / "encyclopedia"
INPUT = ROOT / "recurrence/encyclopedia"
OUT = ROOT / "recurrence/checks/exposure"
METHODS = ("move", "step", "after", "after_step", "base", "base_step")
type Numbers = tuple[int, ...]


def vocabulary(split: str) -> list[str]:
    """Read training spellings followed by new spellings in this split."""
    with (SOURCE / "index/words").open(encoding="utf-8") as base:
        words = [w.rstrip("\n") for w in base]
    with (INPUT / f"{split}.new").open(encoding="utf-8") as new:
        words.extend(w.rstrip("\n") for w in new)
    return words


def numbers(s: str) -> Numbers:
    """Parse one series of IDs."""
    return tuple(map(int, s.split()))


def trials(
    split: str, ids: dict[str, int]
) -> Iterator[tuple[Numbers, Numbers, dict[str, str]]]:
    """Recover the entire prefix and the available answer separately."""
    pos = -1
    row: Numbers = ()
    with (
        (SOURCE / f"{split}.txt").open(encoding="utf-8") as pages,
        (INPUT / f"{split}.tsv").open(encoding="utf-8") as ledger,
    ):
        for item in csv.DictReader(ledger, delimiter="\t"):
            while pos < int(item["row"]):
                pos += 1
                row = tuple(ids[w] for w in next(pages).casefold().split())
            q = int(item["cut"])
            yield row[:q], row[q : q + 6], item


def collect(split: str, words: list[str]) -> set[Numbers]:
    """Collect all queried strings, and record when Prefer calls Move."""
    seen: set[Numbers] = set()
    events: set[tuple[int, int, int]] = set()
    pages: set[int] = set()
    ids = {word: i for i, word in enumerate(words)}
    with (OUT / f"{split}.calls").open("w", encoding="utf-8") as f:
        out = csv.writer(
            f,
            delimiter="\t",
            lineterminator="\n",
            quoting=csv.QUOTE_NONE,
            quotechar=None,
        )
        out.writerow(
            [
                "page",
                "cut",
                "width",
                "step",
                "first_page",
                "first_event",
                "prefix",
                "truth",
                "reply",
            ]
        )
        for p, a, t in trials(split, ids):
            w = int(t["w"])
            seen.add(p[:w])
            if len(a) == 6:
                seen.add(a)
            for name in METHODS:
                z = numbers(t[name])
                if len(z) == 6 and 0 not in z:
                    seen.add(z)
            n, _, _, h = numbers(t["move_vote"])
            if h >= 6 or n < 2:
                continue
            r = int(t["row"])
            event = (r, len(p) + h, w)
            move = numbers(t["move"])
            if move[h : h + w] != p[: min(w, 6 - h)]:
                raise ValueError("Missing transferred Mass")
            out.writerow(
                [
                    r,
                    len(p),
                    w,
                    h,
                    int(r not in pages),
                    int(event not in events),
                    " ".join(words[k] for k in p),
                    " ".join(words[k] for k in a),
                    " ".join(words[k] for k in move if k),
                ]
            )
            pages.add(r)
            events.add(event)
    return seen


def run(split: str) -> None:
    """Demand equality between the expected and recorded query inventory."""
    words = vocabulary(split)
    requested = sorted(collect(split, words))
    with (
        (INPUT / f"{split}.seen").open(encoding="utf-8") as observed,
        (OUT / f"{split}.exact").open("w", encoding="utf-8") as out,
    ):
        for q, line in zip(requested, observed, strict=True):
            z = numbers(line)
            if q != z[4:] or not 1 <= len(q) <= 6 or min(q) <= 0:
                raise ValueError("Unexpected sequence in exposure file")
            print(*z[:4], len(q), *(words[i] for i in q), file=out)
    print(split, len(requested), "queries", flush=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for group in ("dev", "test"):
        run(group)
