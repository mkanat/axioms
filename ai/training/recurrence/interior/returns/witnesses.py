"""Recover the signed interior and the continuation already chosen at a cut."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.literal.audit import binary
from ai.training.prose.literal.prior import EARLIER
from ai.training.recurrence.interior.audit import limits
from ai.training.recurrence.interior.request import WORK, Request
from ai.training.recurrence.ledger import DATA, SOURCE, numbers, records
from ai.training.recurrence.structure.collect import WORK as STRUCTURE
from ai.training.recurrence.structure.collect import Sites

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Record, Seq

HERE = WORK / "returns"


def alphabet(split: str) -> bytes:
    """Classify seen spellings by exactly the earlier 100,000-use criterion."""
    mask = bytearray((DATA / "characters").read_bytes())
    freq = binary(SOURCE / "index" / "counts")
    if len(mask) + 1 != len(freq):
        raise ValueError("Wrong character table")
    for k in range(len(mask)):
        if mask[k] and freq[k + 1] - freq[k] < 100000:
            mask[k] = 2
    unseen = (DATA / f"{split}.new").read_text(encoding="utf-8").splitlines()
    mask.extend(2 * word.isalpha() for word in unseen)
    return bytes(mask)


class Choice(NamedTuple):
    """The retained answer, carried through ten positions for shorter returns."""

    q: Request
    a: int
    z: int
    site: int
    step: int
    support: int
    tie: int
    x: Seq
    y: Seq
    words: Seq

    def surface(self, proposal: Seq) -> Seq:
        """Spell out any earlier transfer of an opening X."""
        return tuple(t if t >= 0 else self.q.visible[-t - 1] for t in proposal[:6])


def select(q: Request, ballots: Iterator[Record]) -> tuple[int, int, int]:
    """Retain every coincident request in the older exact-alignment ledger."""
    if q.sites == 1:
        return q.first, 0, 0
    r = next(ballots)
    if (int(r["index"]), int(r["row"]), int(r["cut"])) != (q.number, q.row, q.cut):
        raise ValueError("Changed cut")
    return numbers(r["tie"])[3], int(r["a"]), int(r["z"])


def opening(number: int, d: Record, t: str, w: int) -> Request:
    """Join only on prefix identifiers, retaining each visible position once."""
    r, q = int(d["row"]), int(d["cut"])
    line = numbers(t)
    if line[:2] != (r, q):
        raise ValueError("Different request")
    return Request(
        number,
        r,
        q,
        int(d["frame"]),
        int(d["w"]),
        int(d["b"]),
        int(d["c"]),
        w,
        int(d["pool_sites"]),
        int(d["matched"]),
        int(d["sites"]),
        numbers(d["move_vote"])[2],
        line[2 : q + 2],
    )


def future(s: Sites, q: Request, index: int) -> tuple[Seq, Seq, int]:
    """Retain literal tokens around a prior training return as far as needed."""
    row, cut, width, step = s.raw[4 * index : 4 * index + 4]
    start = s.starts[row]
    y = tuple(s.text[start + width : start + cut])
    words = tuple(
        s.text[start + cut : min(s.starts[row + 1], start + cut + 10 + width)]
    )
    if step < 6:
        if words[step : step + width] != tuple(s.text[start : start + width]):
            raise ValueError("No training return")
        words = (*words[:step], *range(-1, -q.width - 1, -1), *words[step + width :])
    return y, words[:10], step


def candidate(
    s: Sites, q: Request, d: Record, ballots: Iterator[Record]
) -> Choice | None:
    """Keep only active decisions with two nonempty residual intervals."""
    index, a, z = select(q, ballots)
    count, tied, _, h = numbers(d["move_vote"])
    if q.matched <= q.literal and h == 6:
        return None
    y, words, step = future(s, q, index)
    p = q.visible[q.width :]
    if not a:
        a, z = limits(p, y, q)
        z = max(z, q.literal)
    if min(len(p), len(y)) <= a + z:
        return None
    return Choice(q, a, z, index, step, count, tied, p[a:-z], y[a:-z], words)


def choices(split: str, source: Sites | None = None) -> Iterator[Choice]:
    """Restore all candidate-generating requests, including lone witnesses."""
    s = Sites() if source is None else source
    prose = EARLIER / "prose"
    one = binary(prose / "literal" / f"{split}.one")
    starts = binary(prose / split / "starts")
    ballots = records(WORK / f"{split}.prefix.votes")
    prior = records(STRUCTURE / f"{split}.exact.tsv")
    with (DATA / f"{split}.requests").open(encoding="utf-8") as f:
        for i, (t, d) in enumerate(zip(f, prior, strict=True)):
            row, q = int(d["row"]), int(d["cut"])
            w = one[8 * (starts[row] + q - row - 3)]
            if q - int(d["w"]) <= max(int(d["matched"]), int(d["b"]) + w):
                continue
            item = candidate(s, opening(i, d, t, w), d, ballots)
            if item is not None:
                yield item
    if next(ballots, None) is not None:
        raise ValueError("Missing requests")
