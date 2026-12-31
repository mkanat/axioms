"""Hold earlier positions fixed to test which further returns move together."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .sites import Evidence, Source, Words


class Claim(NamedTuple):
    """A decision and its evidence derived before seeing any author's reply."""

    request: int
    donor: str
    interval: str
    view: str
    known: int
    p: int
    k: int
    extra: int
    x: int
    y: int
    others: int
    moves: int
    stays: int
    earlier: str

    def category(self, minimum: int) -> str:
        """Keep competing kinds of evidence distinct."""
        if not self.others:
            return "no_witness"
        if self.moves >= minimum:
            return "both" if self.stays >= minimum else "moves"
        return "stays" if self.stays >= minimum else "neither"


def interval(s: Source, extra: int, k: int, view: str) -> Words:
    """Address comparisons keep the unspecialized spelling X literal."""
    raw = s.raw[extra:k]
    return tuple(-1 if w == s.y else w for w in raw) if view == "marked" else raw


def select(
    rows: list[Source], extra: int, *, outside: bool
) -> tuple[int, Source] | None:
    """Take earliest further repetition of the differing Mass, then earliest address."""
    start, stop = (6, extra + 12) if outside else (extra, 6)
    for k in range(start, stop):
        for row in rows:
            if row.raw[k] == row.y:
                return k, row
    return None


def comparisons(e: Evidence, group: list[Source]) -> Iterator[Claim]:
    """Choose each occurrence once before testing independent support."""
    for label, rows in (("donor", [e.win]), ("any", group)):
        for outside in (True, False):
            choice = select(rows, e.extra, outside=outside)
            if not choice:
                continue
            k, a = choice
            for view in ("raw", "marked"):
                prior = interval(a, e.extra, k, view)
                eligible = [
                    b
                    for b in group
                    if b.article != a.article
                    and b.y != a.y
                    and interval(b, e.extra, k, view) == prior
                ]
                staged = e.inserted[: e.extra] + tuple(
                    a.x if w < 0 else w for w in prior
                )
                if len(staged) != k or not all(staged):
                    raise ValueError("Unexpected End in proposed earlier words")
                yield Claim(
                    e.opening.i,
                    label,
                    "outside" if outside else "inside",
                    view,
                    int(e.known),
                    a.p,
                    k,
                    e.extra,
                    a.x,
                    a.y,
                    len({b.article for b in eligible}),
                    len({b.article for b in eligible if b.raw[k] == b.y}),
                    len({b.article for b in eligible if b.raw[k] == a.y}),
                    " ".join(map(str, staged)),
                )
