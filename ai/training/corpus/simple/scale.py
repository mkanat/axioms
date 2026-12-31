"""Measure agreement between openings and the later paragraphs of other accounts."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from contextlib import ExitStack
from itertools import chain, islice
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.simple.pair import COHORTS, EVALUATION, folder
from ai.training.corpus.simple.source import DEST

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

type Row = tuple[bytes, ...]
type Source = tuple[Row, ...]


class Page(NamedTuple):
    """Treat a document as a position sequence with specified row boundaries."""

    ordinal: int
    target: Row
    lead: Row
    later: Source
    screened: bool

    def size(self) -> tuple[int, int, int, int]:
        """Sort by the amount of material supplied before looking for agreement."""
        return sum(map(len, self.later)), len(self.later), len(self.lead), self.ordinal


def pages(base: Path, part: str) -> list[Page]:
    """Read one cohort and partition, giving every distinct spelling one byte string."""
    lexicon: dict[bytes, bytes] = {}

    def tokens(raw: bytes) -> Row:
        return tuple(
            lexicon.setdefault(w, w) for w in raw.decode().casefold().encode().split()
        )

    fields = ("en.txt", "simple.txt", "spans", "overlap", "marks", "legacy")
    out = []
    with ExitStack() as stack:
        files = [
            stack.enter_context((base / f"{part}.{name}").open("rb")) for name in fields
        ]
        rows = stack.enter_context((base / f"{part}.simple.all").open("rb"))
        start = 0
        for i, (en, simple, span, ledger, mark, old) in enumerate(
            zip(*files, strict=True)
        ):
            a, b = tokens(en), tokens(simple)
            left, stop = map(int, span.split())
            body = tuple(map(tokens, islice(rows, stop - left)))
            if (
                left != start
                or len(body) != stop - left
                or (body[0] if body else ()) != b
            ):
                raise ValueError("Misaligned source rows")
            start = stop
            run, clean = map(int, ledger.split()[-2:])
            screened = bool(
                clean and not int(mark) and not int(old) and run < min(len(a), len(b))
            )
            out.append(Page(i, a, b, body[1:], screened))
        if rows.read(1):
            raise ValueError("Extra source rows")
    return out


def swaps(pages: list[Page]) -> Iterator[list[Page]]:
    """Swap adjacent tails and cycle the last three if needed, with no self-matches."""
    ordered = sorted(pages, key=Page.size)
    if len(ordered) < 2:
        raise ValueError("A cohort needs at least two pages")
    offset = 0
    while offset < len(ordered):
        size = 3 if len(ordered) - offset == 3 else 2
        yield ordered[offset : offset + size]
        offset += size


def increasing(target: Row, source: Iterable[bytes]) -> int:
    """Match positions in order, permitting gaps of any width in either account."""
    # At each source boundary best[j] is the maximum number of matched
    # positions up to that boundary and target boundary j. A final match
    # extends the two shorter prefixes. Otherwise at least one end is unused.
    best = [0] * (len(target) + 1)
    wanted = set(target)
    for w in source:
        if w not in wanted:
            continue
        diagonal = 0
        for j, t in enumerate(target, 1):
            old = best[j]
            if w == t:
                best[j] = diagonal + 1
            elif best[j - 1] > old:
                best[j] = best[j - 1]
            diagonal = old
    return best[-1]


class Proposals(NamedTuple):
    """One literal answer for a Collection, vetoed by a short or conflicting example."""

    answers: dict[Row, Row | None]
    anywhere: set[Row]
    attached: set[Row]


def issue(source: Source) -> Proposals:
    """Issue without seeing the ordinary account. Only real positions in a row count."""
    answers: dict[Row, Row | None] = {}
    anywhere: set[Row] = set()
    attached: set[Row] = set()
    for row in source:
        anywhere.update(row[j : j + 6] for j in range(len(row) - 5))
        for j in range(2, len(row) + 1):
            key = row[j - 2 : j]
            supply = row[j : j + 6] if j + 6 <= len(row) else None
            if supply:
                attached.add(row[j - 2 : j + 6])
            if answers.setdefault(key, supply) != supply:
                answers[key] = None
    return Proposals(answers, anywhere, attached)


class Result(NamedTuple):
    """Position totals for one document and the starts of its correct continuations."""

    totals: Counter[str]
    correct: set[int]


def score(source: Source, target: Row) -> Result:
    """Check proposals against all eligible starts and calculate the two order bounds."""
    proposals = issue(source)
    inventory = Counter(chain.from_iterable(source))
    available = (inventory & Counter(target)).total()
    ordered = increasing(target, chain.from_iterable(source))
    if ordered > available:
        raise ValueError("Ordered count exceeds supply")
    counts: Counter[str] = Counter(
        supplied=inventory.total(),
        available=available,
        ordered=ordered,
        complete=int(available == len(target)),
        complete_ordered=int(ordered == len(target)),
        anywhere=0,
        attached=0,
        answered=0,
    )
    hits: set[int] = set()
    for i in range(2, len(target) - 5):
        expected = target[i : i + 6]
        answer = proposals.answers.get(target[i - 2 : i])
        counts["anywhere"] += expected in proposals.anywhere
        counts["attached"] += target[i - 2 : i + 6] in proposals.attached
        counts["answered"] += answer is not None
        if answer == expected:
            hits.add(i)
    counts["correct"] = len(hits)
    if len(hits) > counts["attached"] or counts["attached"] > counts["anywhere"]:
        raise ValueError("Unobserved continuation")
    return Result(counts, hits)


def contrast(a: int, b: int) -> str:
    """Classify a complete, mutually dependent group as a win, tie or loss."""
    return "win" if a > b else "loss" if a < b else "tie"


def block(pages: list[Page]) -> Counter[str]:
    """Keep each exchange of later rows in one block."""
    out: Counter[str] = Counter(blocks=1, pages=len(pages))
    for page, other in zip(pages, pages[1:] + pages[:1], strict=True):
        if page.ordinal == other.ordinal:
            raise ValueError("Self control")
        target = page.target
        lead = (page.lead,)
        small = score(lead, target)
        full = score(lead + page.later, target)
        swap = score(lead + other.later, target)
        out["positions"] += len(target)
        out["trials"] += max(0, len(target) - 7)
        out["gained"] += len(full.correct - small.correct)
        out["lost"] += len(small.correct - full.correct)
        for name, result in (("lead", small), ("full", full), ("swap", swap)):
            for field, n in result.totals.items():
                out[f"{name}_{field}"] += n
    if out["full_supplied"] != out["swap_supplied"]:
        raise ValueError("Unequal supply")
    if out["gained"] - out["lost"] != out["full_correct"] - out["lead_correct"]:
        raise ValueError("Inconsistent movement")
    for field in ("ordered", "correct"):
        outcome = contrast(out[f"full_{field}"], out[f"swap_{field}"])
        out[f"{field}_{outcome}"] += 1
    return out


def compare(data: list[Page]) -> dict[str, Counter[str]]:
    """Keep every page and separately count exchanges passing the exposure screens."""
    all_rows: Counter[str] = Counter()
    screened: Counter[str] = Counter()
    for group in swaps(data):
        totals = block(group)
        all_rows.update(totals)
        if all(p.screened for p in group):
            screened.update(totals)
    if all_rows["pages"] != len(data):
        raise ValueError("Missed page")
    return {"all": all_rows, "screened": screened}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("development", "evaluation"))
    args = parser.parse_args()
    parts = ("calibrate", "dev") if args.phase == "development" else EVALUATION
    results = {
        f"{s}/{c}": compare(pages(folder(DEST, c), s)) for s in parts for c in COHORTS
    }
    print(json.dumps(results, indent=2, sort_keys=True))
