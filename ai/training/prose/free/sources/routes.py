"""Find when every reconstruction must use both sources or revisit a source."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.reading.material import LIMIT
from ai.training.prose.free.sources.passages import contrast

if TYPE_CHECKING:
    from collections import Counter

    from ai.training.prose.free.sources.passages import Table
    from ai.training.prose.free.sources.records import Evidence, Trace

IMPOSSIBLE = LIMIT + 1


class Costs(NamedTuple):
    """Minimum pieces under unrestricted and six restricted source orders."""

    best: int
    t: int
    a: int
    ta: int
    at: int
    tat: int
    ata: int

    def needs_both(self, cap: int) -> bool:
        """Check whether neither training alone nor the article alone meets the limit."""
        return min(self.t, self.a) > cap

    def needs_return(self, cap: int) -> bool:
        """Require at least two changes to meet the limit."""
        return min(self.ta, self.at) > cap


EMPTY = Costs(0, 0, 0, 0, 0, 0, 0)
NONE = Costs(*([IMPOSSIBLE] * 7))


def extend(n: int) -> int:
    """Add a piece to any permitted prefix."""
    return min(n + 1, IMPOSSIBLE)


def costs(rows: Evidence) -> list[Costs]:
    """Either omit the last source or consume its entire longest matching ending."""
    out = [EMPTY]
    for k, r in enumerate(rows[1:], start=1):
        train = r.train.width
        article = max(r.earlier.width, r.prefix.width)
        x = out[max(k - train, 0)] if train else NONE
        y = out[max(k - article, 0)] if article else NONE
        t, a = extend(x.t), extend(y.a)
        ta, at = min(t, extend(y.ta)), min(a, extend(x.at))
        tat, ata = min(ta, extend(x.tat)), min(at, extend(y.ata))
        out.append(Costs(extend(min(x.best, y.best)), t, a, ta, at, tat, ata))
    return out


def record(c: Counter[str], r: Costs) -> None:
    """Separate necessity at the minimum from necessity at any number of pieces."""
    c["n"] += 1
    c["outside"] += r.best > 1
    if r.best == IMPOSSIBLE:
        c["unavailable"] += 1
        return
    c["min_t"] += r.best == r.t
    c["min_a"] += r.best == r.a
    c["min_mix"] += r.needs_both(r.best)
    c["min_return"] += r.needs_return(r.best)
    c["forced_mix"] += r.needs_both(LIMIT)
    c["forced_return"] += r.needs_return(LIMIT)
    if r.needs_return(r.best):
        contrast(c, "two", a=r.tat == r.best, b=r.ata == r.best)
        c["min_three_plus"] += min(r.tat, r.ata) > r.best
    elif r.needs_both(r.best):
        contrast(c, "one", a=r.ta == r.best, b=r.at == r.best)


def routes(table: Table, pairs: Table, group: str, drafts: dict[str, Trace]) -> None:
    """Check all nonempty passages and pairs of two full sixes on the same openings."""
    first = {}
    for method, t in drafts.items():
        if not t.answer.words:
            continue
        path = costs(t.rows)
        record(table.at(group, method, "all"), path[-1])
        if len(path) > 12:
            first[method] = path[12]
            record(table.at(group, method, "first12"), path[12])
    if "combined6" in first and "history6" in first:
        c = pairs.at(group)
        c["paired"] += 1
        x, y = first["combined6"], first["history6"]
        for key, a, b in (("min", x.best, y.best), ("forced", LIMIT, LIMIT)):
            contrast(c, key + "_mix", a=x.needs_both(a), b=y.needs_both(b))
            contrast(c, key + "_return", a=x.needs_return(a), b=y.needs_return(b))
