"""Verify signed cells against the rows and replay every pilot occurrence."""

from __future__ import annotations

import argparse
from array import array
from itertools import combinations
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import STEP, UNAVAILABLE, numbers
from ai.training.prose.overlap.pairs.prepare import CUT, EXCHANGE, SIX, WRITERS

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

WITNESS = Struct("<Q10I")
FIELDS = Struct("<30H")
type Answer = tuple[int, ...]
type Table = dict[int, int]


def read(fmt: Struct, path: Path) -> Iterator[Answer]:
    """Read a headerless table of fixed-length integer records."""
    return fmt.iter_unpack(path.read_bytes())


def replay(training: Path, witnesses: Path) -> None:
    """Build the small matrix from scratch, without any lookup in the C++ program."""
    rows = witnesses.read_bytes()
    expected = {key: [0] * 10 for key, *_ in WITNESS.iter_unpack(rows)}
    text = numbers(training)
    for pos, a in enumerate(text):
        if a:
            for i, b in enumerate(text[pos + 1 : pos + 6]):
                if not b:
                    break
                key = (a << 32) + b if a <= b else (b << 32) + a
                cell = i if a <= b else i + 5
                known = expected.get(key)
                if known is not None and not known[cell]:
                    known[cell] = pos
    for key, *positions in WITNESS.iter_unpack(rows):
        if expected[key] != positions:
            raise ValueError(f"Direct occurrence differs for pair {key}")
    print("pilot pairs replayed", len(expected))


def occurrences(training: Path, witnesses: Path) -> None:
    """Read every positive cell in its training paragraph, respecting End."""
    n = training.stat().st_size // 4
    bins = [array("Q") for _ in range(0, n, STEP)]
    words = numbers(witnesses)
    for row in range(0, len(words), 12):
        for k, p in enumerate(words[row + 2 : row + 12]):
            if p:
                bins[p // STEP].append((p << 32) + row + 2 + k)
    with training.open("rb") as stream:
        for j, group in enumerate(bins):
            stream.seek(j * STEP * 4)
            text = memoryview(stream.read(4 * (STEP + 5))).cast("I")
            for packed in group:
                p, index = (packed >> 32) - j * STEP, packed & UNAVAILABLE
                row = index - index % 12
                k = index - row - 2
                a, b = words[row + 1], words[row]
                if k >= 5:
                    a, b = b, a
                t = p + k % 5 + 1
                if text[p] != a or text[t] != b or 0 in text[p + 1 : t]:
                    raise ValueError(f"Bad pair witness at {j * STEP + p}")
    print("positive cells re-read", sum(map(len, bins)))


def matrix(path: Path) -> Table:
    """Restore the observed ten-bit sets from the first-position witnesses."""
    observed: Table = {}
    last = 0
    for key, *positions in WITNESS.iter_unpack(path.read_bytes()):
        if key <= last:
            raise ValueError("Repeated or unordered pair key")
        last = key
        mask = sum(1 << k for k, p in enumerate(positions) if p)
        if key >> 32 == key & UNAVAILABLE:
            if mask > 31:
                raise ValueError("Self pair has two representations")
            mask |= mask << 5
        observed[key] = mask
    return observed


def oriented(observed: Table, a: int, b: int) -> int:
    """Read offsets of b relative to a, reversing signs if necessary."""
    if a <= b:
        return observed[(a << 32) + b]
    m = observed[(b << 32) + a]
    return (m % 32) * 32 + m // 32


def complete(answer: Answer) -> bool:
    """Check consistent early stop or explicit abstention."""
    if UNAVAILABLE in answer:
        if answer != (UNAVAILABLE,) * 6:
            raise ValueError("Ill-formed abstention")
        return False
    if 0 in answer:
        if any(answer[answer.index(0) :]):
            raise ValueError("Mass after End")
        return False
    return True


def crossing(left: Answer, answer: Answer) -> Iterable[tuple[int, int, int]]:
    """Enumerate all positions on opposite sides with distance at most five."""
    for i, a in enumerate(left, start=-4):
        for j, b in enumerate(answer, start=1):
            if j - i <= 5:
                yield a, b, j - i


def inside(answer: Answer) -> Iterable[tuple[int, int, int]]:
    """Enumerate internal position pairs once, retaining repeated Masses."""
    for (i, a), (j, b) in combinations(enumerate(answer), 2):
        yield a, b, j - i


def check(
    observed: Table, cells: Answer, pairs: Iterable[tuple[int, int, int]]
) -> tuple[bool, ...]:
    """Compare stored masks and return the exact signed observations."""
    supported = []
    for mask, (a, b, d) in zip(cells, pairs, strict=True):
        if oriented(observed, a, b) != mask:
            raise ValueError("Wrong pair or direction")
        supported.append(bool(mask & (1 << (d - 1))))
    return tuple(supported)


def answers(work: Path, observed: Table, name: str, *, literal: bool) -> None:
    """Check all requested cells, and forced cells after literal writing."""
    source = (work / name).read_bytes()
    cuts = read(CUT, work / "cuts")
    cells = FIELDS.iter_unpack((work / (name + ".cells")).read_bytes())
    widths = numbers(work / "one.widths") if literal else memoryview(b"").cast("I")
    three = numbers(work / "three.widths") if literal else memoryview(b"").cast("I")
    full = 0
    for i, (cut, a, pair) in enumerate(
        zip(cuts, SIX.iter_unpack(source), cells, strict=True)
    ):
        if not complete(a):
            if any(pair):
                raise ValueError("Cells saved for incomplete answer")
            continue
        full += 1
        internal = check(observed, pair[:15], inside(a))
        joined = check(observed, pair[15:], crossing(cut[-5:], a))
        if name in WRITERS:
            width = widths[7 * i] if name.startswith("one_") else three[i]
            if not all(internal) or not width:
                raise ValueError("Unobserved internal cell of a copied answer")
            if width >= 5 and not all(joined):
                raise ValueError("Unobserved joined cell within a copied span")
        elif literal and name == "author":
            adjacent = [joined[10], *(internal[j] for j in (0, 5, 9, 12, 14))]
            for t, present in enumerate(adjacent, start=1):
                if (widths[7 * i + t] >= 2) != present:
                    raise ValueError("Adjacent pair disagrees with literal lookup")
    print("complete replies verified", name, full)


def exchanges(work: Path, observed: Table, name: str) -> None:
    """Check pairing conditions, new origins, and the assignment count."""
    cuts = list(read(CUT, work / "cuts"))
    author = list(read(SIX, work / name))
    ledger = read(EXCHANGE, work / "exchanges")
    cells = read(FIELDS, work / (name + ".exchanges"))
    used = [set[int]() for _ in range(5)]
    sparse = [set[int]() for _ in range(5)]
    full = 0
    for (k, i, j, unique), pair in zip(ledger, cells, strict=True):
        a, b = cuts[i], cuts[j]
        if (
            k not in range(1, 5)
            or a[2] == b[2]
            or a[-k:] != b[-k:]
            or a[-k - 1] == b[-k - 1]
        ):
            raise ValueError("Pair shared the wrong suffix")
        if (
            i in used[k]
            or j in used[k]
            or (unique and (a[2] in sparse[k] or b[2] in sparse[k]))
        ):
            raise ValueError("Invalid pairing")
        used[k].update((i, j))
        if unique:
            sparse[k].update((a[2], b[2]))
        if complete(author[i]) and complete(author[j]):
            check(observed, pair[:15], crossing(a[-5:], author[j]))
            check(observed, pair[15:], crossing(b[-5:], author[i]))
            full += 1
        elif any(pair):
            raise ValueError("Cells saved for incomplete exchange")
    print("complete exchanges verified", name, full)


def audit(root: Path, split: str, *, pilot: bool, author_only: bool) -> None:
    """Run independent training and held-out position checks."""
    work = root / "prose" / "overlap" / "pairs" / split
    training = root / "links" / "index" / "text"
    witnesses = work / "witnesses"
    if pilot:
        replay(training, witnesses)
    occurrences(training, witnesses)
    observed = matrix(witnesses)
    answers(work, observed, "author", literal=not author_only)
    if not author_only:
        for writer in WRITERS:
            answers(work, observed, writer, literal=True)
            exchanges(work, observed, writer)
    exchanges(work, observed, "author")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--author-only", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    base = ROOT / "prose" / "pilot" if args.pilot else ROOT
    audit(base, args.split, pilot=args.pilot, author_only=args.author_only)
