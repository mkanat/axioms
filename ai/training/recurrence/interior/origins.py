"""Separate support for the answer, internal origins and order among shared Masses."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.literal.audit import binary
from ai.training.prose.literal.prior import EARLIER
from ai.training.recurrence.interior.audit import donor
from ai.training.recurrence.interior.report import proposal, through_end
from ai.training.recurrence.interior.request import WORK, Request
from ai.training.recurrence.ledger import DATA, clean, numbers, records
from ai.training.recurrence.novel import exposures
from ai.training.recurrence.structure.collect import Sites

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.recurrence.ledger import Record, Seq


class Election(NamedTuple):
    """One whole-answer tie with a nonempty residual in the writer's input."""

    q: Request
    votes: Record
    ids: Seq


def ties(split: str) -> Iterator[Election]:
    """Recover all offered sites, including those that supplied losing proposals."""
    votes = records(WORK / f"{split}.prefix.votes")
    with (
        (WORK / f"{split}.prefix").open(encoding="utf-8") as f,
        (WORK / f"{split}.prefix.tied").open(encoding="utf-8") as choices,
    ):
        for line, d in zip(f, votes, strict=True):
            n, _, tied, first = numbers(d["edge"])
            if not tied or not int(d["size"]):
                continue
            q = Request.parse(line)
            i, *ids = numbers(next(choices))
            if (i, len(ids), first) != (q.number, n, q.first):
                raise ValueError("Missing candidates")
            yield Election(q, d, tuple(ids))
        if next(choices, None):
            raise ValueError("Unused candidates")


class Projection(NamedTuple):
    """The strongest overlay and its relation to the original two origins."""

    shared: Counter[int]
    offsets: dict[int, list[int]]
    anywhere: int
    ends: int
    separated: bool
    distinct: bool


def project(x: Seq, y: Seq, letters: bytes) -> Projection:
    """Enumerate positions of the same Mass, then count distinct query addresses."""
    rows: dict[int, list[int]] = defaultdict(list)
    for j, v in enumerate(y):
        rows[v].append(j)
    hits: dict[int, list[int]] = defaultdict(list)
    for i, v in enumerate(x):
        for j in rows.get(v, ()):
            hits[j - i].append(i)
    n = max(map(len, hits.values()), default=0)
    ends = max(len(hits.get(0, ())), len(hits.get(len(y) - len(x), ())))
    best = {k: v for k, v in hits.items() if len(v) == n}
    separated = bool(n) and all(u[-1] - u[0] + 1 > n for u in best.values())
    distinct = bool(n) and all(
        len({x[i] for i in u if letters[x[i]]}) >= 2 for u in best.values()
    )
    return Projection(Counter(x) & Counter(y), best, n, ends, separated, distinct)


def restricted(current: Election, s: Sites, letters: bytes) -> dict[str, Projection]:
    """Match spellings and multiplicities among selected donor rows."""
    q, d, _ = current
    a = int(d["a"])
    z = int(d["z"])
    x = q.visible[q.width + a : -z]

    def pick(key: str) -> Projection:
        index = numbers(d[key])[3]
        y = donor(s, q, index).p[a:-z]
        return project(x, y, letters)

    return {k: pick(k) for k in ("tie", "tie_mass", "tie_reverse")}


def panels(u: dict[str, Projection]) -> Iterator[str]:
    """Require that every strongest overlay has the stated property."""
    yield "all"
    t = u["tie"]
    inferred = t.anywhere >= 2 and t.anywhere > t.ends
    if inferred:
        yield "new_origin"
        if t.separated:
            yield "separated"
        if t.distinct:
            yield "different_words"
        if t.separated and t.distinct:
            yield "both"
    for k in ("tie_mass", "tie_reverse"):
        if t.shared == u[k].shared:
            yield "same_terms_" + k
        if t.shared.total() == u[k].shared.total():
            yield "same_total_" + k
    if t.shared == u["tie_mass"].shared == u["tie_reverse"].shared:
        yield "same_three"


class Answer(NamedTuple):
    """Report correct answers on the same complete six-token opportunities."""

    row: int
    frame: int
    any_offer: bool
    leading: bool
    scores: dict[str, bool]


NAMES = ("edge", "tie_mass", "tie_reverse", "tie_slide", "tie", "column", "column_both")


def assess(s: Sites, e: Election, target: Seq) -> Answer:
    """Read outcomes only after all votes, ties and choices have been saved."""
    q, d, ids = e
    x = q.visible[: q.width]
    symbolic = tuple(range(-1, -1 - q.width, -1))
    counts = Counter(proposal(s, i, symbolic, post=False)[0] for i in ids)
    top = counts.most_common(2)
    if top[0][1] != top[1][1] or top[0][1] != numbers(d["edge"])[1]:
        raise ValueError("Expected a tied leading proposal")
    matches = {
        a for a in counts if tuple(w if w >= 0 else x[-w - 1] for w in a) == target
    }
    active = any(counts[a] == top[0][1] for a in matches)
    scores = {}
    for key in NAMES:
        origin = numbers(d[key])[3]
        p = proposal(s, origin, symbolic, post=False)[0]
        if counts[p] != top[0][1]:
            raise ValueError("Selection outside co-leading answers")
        scores[key] = p in matches
    return Answer(q.row, q.frame, bool(matches), active, scores)


@dataclass
class Count:
    """Track the largest net page and frame gain and both directions of change."""

    n: int = 0
    available: int = 0
    leading: int = 0
    replies: Counter[str] = field(default_factory=Counter)
    gains: Counter[str] = field(default_factory=Counter)
    losses: Counter[str] = field(default_factory=Counter)
    pages: Counter[int] = field(default_factory=Counter)
    frames: Counter[int] = field(default_factory=Counter)

    def add(self, t: Answer) -> None:
        """Keep ordinary denominators and the subset in reach of a tie decision."""
        self.n += 1
        self.available += t.any_offer
        self.leading += t.leading
        u = t.scores["tie"]
        for k, v in t.scores.items():
            self.replies[k] += v
            self.gains[k] += u and not v
            self.losses[k] += v and not u
        diff = int(u) - int(t.scores["edge"])
        self.pages[t.row] += diff
        self.frames[t.frame] += diff

    def show(self, name: str) -> None:
        """Compare every other vote against the same shifted choice."""
        print(
            name,
            self.n,
            self.available,
            self.leading,
            len(self.pages),
            len(self.frames),
            max(self.pages.values()),
            max(self.frames.values()),
            *(f"{self.replies[k]}/{self.gains[k]}/{self.losses[k]}" for k in NAMES),
        )


def detail(
    file: TextIO, e: Election, t: Answer, r: Projection, labels: list[str]
) -> None:
    """Index only the disagreements with one exact answer, without storing prose."""
    q = e.q
    if t.scores["tie"] != t.scores["edge"]:
        print(
            q.row,
            q.cut,
            q.frame,
            r.anywhere,
            r.ends,
            *(int(t.scores[k]) for k in NAMES),
            ",".join(labels),
            file=file,
        )


def run(split: str) -> None:
    """Quote ceilings and tests of whether a changed origin was actually employed."""
    at = EARLIER / "prose" / split
    text = binary(at / "text")
    starts = binary(at / "starts")
    letters = (DATA / "characters").read_bytes()
    seen = exposures(split)
    passed = clean(split)
    s = Sites()
    counts: dict[str, Count] = defaultdict(Count)
    pages: set[int] = set()
    with (WORK / f"{split}.changes").open("w", encoding="utf-8") as changes:
        print("row cut frame best ends", *NAMES, "groups", file=changes)
        for e in ties(split):
            q = e.q
            if q.matched <= q.literal and s.raw[4 * q.first + 3] >= 6:
                continue
            x = restricted(e, s, letters)
            labels = list(panels(x))
            if "new_origin" in labels and q.row not in pages:
                labels.append("first_new_origin")
                pages.add(q.row)
            i = starts[q.row]
            if tuple(text[i : i + q.cut]) != q.visible:
                raise ValueError("Wrong visible prefix")
            target = through_end(tuple(text[i + q.cut : i + q.cut + 6]))
            if len(target) != 6 or 0 in target:
                continue
            if q.row in passed:
                labels.append("clear")
            if seen[target].paragraph < 0:
                labels.append("unseen")
            t = assess(s, e, target)
            for key in labels:
                counts[key].add(t)
            detail(changes, e, t, x["tie"], labels)
    print("group n available leading pages frames largest_page largest_frame", *NAMES)
    print("Each method gives hits/Tie-only/method-only")
    for k, v in counts.items():
        v.show(k)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
