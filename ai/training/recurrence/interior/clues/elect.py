"""Use an omitted Mass to choose the first contested position of a tied reply."""

from __future__ import annotations

from array import array
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.interior.audit import donor, scope, select
from ai.training.recurrence.interior.origins import Election, ties
from ai.training.recurrence.interior.report import proposal
from ai.training.recurrence.interior.request import WORK, Request
from ai.training.recurrence.ledger import numbers, records

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Seq
    from ai.training.recurrence.structure.collect import Sites


def openings(s: Sites, split: str) -> Iterator[Election]:
    """Use exactly the active, nonempty ties on the earlier opening task."""
    for e in ties(split):
        q = e.q
        if q.matched > q.literal or s.raw[4 * q.first + 3] < 6:
            yield e


def post(s: Sites, split: str, kind: str) -> Iterator[Election]:
    """Replay renewed alignments with an observed or generated second X."""
    records_held = records(WORK / f"{split}.{kind}.votes")
    with (WORK / f"{split}.{kind}").open(encoding="utf-8") as f:
        for line, d in zip(f, records_held, strict=True):
            n, _, tied, _ = numbers(d["edge"])
            if not tied or not int(d["size"]):
                continue
            q = Request.parse(line)
            group = select(q, [donor(s, q, i) for i in scope(s, q)])
            if (group.a, group.z, len(group.entries)) != (int(d["a"]), int(d["z"]), n):
                raise ValueError("Different renewed alignment")
            yield Election(q, d, tuple(t.site for t in group.entries))


class Candidate(NamedTuple):
    """One symbolic reply and all of its supporters."""

    answer: Seq
    sites: Seq
    inner: Seq
    columns: Seq
    match: Seq


def offer(s: Sites, q: Request, i: int) -> Seq:
    """Keep markers distinct until after the complete vote."""
    return proposal(s, i, tuple(range(-1, -1 - q.width, -1)), post=not q.matched)[0]


def positions(x: Seq) -> dict[int, list[int]]:
    """Map each Mass to its complete set of observed positions."""
    out: dict[int, list[int]] = defaultdict(list)
    for i, t in enumerate(x):
        out[t].append(i)
    return out


def shifted(where: dict[int, list[int]], n: int, y: Seq) -> Seq:
    """Recreate Tie's ordering before the new intervention."""
    votes: Counter[int] = Counter()
    for j, t in enumerate(y):
        for i in where.get(t, ()):
            votes[j - i] += 1
    a = votes[0]
    b = votes[len(y) - n]
    return max(votes.values(), default=0), max(a, b), min(a, b)


def witness(s: Sites, e: Election, x: Seq, sites: Seq) -> tuple[Seq, Seq]:
    """Find the best supporter, number with that rank, and earliest such site."""
    q, d, _ = e
    a, z = int(d["a"]), int(d["z"])
    index = positions(x)
    rank: Seq = ()
    count = 0
    chosen = 0
    inside: Seq = ()
    for i in sites:
        y = donor(s, q, i).p[a:-z]
        key = shifted(index, len(x), y)
        if key > rank:
            rank = key
            count = 1
            chosen = i
            inside = y
        elif key == rank:
            count += 1
    return (*rank, count, -chosen), inside


def first_difference(offers: list[Seq]) -> int:
    """Find the earliest disputed position even when an End participates."""
    for i in range(6):
        if len({a[i] for a in offers}) > 1:
            return i
    raise ValueError("No disputed position")


class Contest(NamedTuple):
    """The omitted interval, the remainder, the first dispute and the offers."""

    inner: Seq
    outside: Seq
    h: int
    rows: list[Candidate]

    @property
    def active(self) -> bool:
        """Require literal, real proposals at the disputed position."""
        return all(row.answer[self.h] > 0 for row in self.rows)


def contest(s: Sites, e: Election) -> Contest:
    """Rank every leading proposal by the earlier Tie and column procedures."""
    q, d, sites = e
    cols: Counter[Seq] = Counter()
    supporters: dict[Seq, list[int]] = defaultdict(list)
    for i in sites:
        value = offer(s, q, i)
        supporters[value].append(i)
        for k in range(1, min(5, len(value)) + 1):
            cols[value[:k]] += 1
    top = numbers(d["edge"])[1]
    a, z = q.width + int(d["a"]), int(d["z"])
    x = q.visible[a:-z]
    rows = []
    for t, indices in supporters.items():
        if len(indices) > top:
            raise ValueError("Wrong count")
        if len(indices) == top:
            key, y = witness(s, e, x, tuple(indices))
            scores = tuple(cols[t[:k]] for k in range(1, 6))
            rows.append(Candidate(t, tuple(indices), y, scores, key))
    h = first_difference([c.answer for c in rows])
    return Contest(x, q.visible[:a] + q.visible[-z:], h, rows)


def occurrences(x: Seq, w: int) -> tuple[int, ...]:
    """Read every occurrence of the discriminating Mass in this interval."""
    return tuple(i for i, t in enumerate(x) if t == w)


def matches(x: Seq, y: Seq, h: int) -> tuple[int, int]:
    """Align the answer on the disputed Mass and count matches or intact lengths."""
    signed = run = 0
    for i in occurrences(x, y[h]):
        same = 1
        contiguous = 1
        for step in (-1, 1):
            a, b = i + step, h + step
            still = True
            while 0 <= a < len(x) and 0 <= b < len(y):
                ok = x[a] == y[b]
                same += ok
                still &= ok
                contiguous += still
                a += step
                b += step
        signed = max(signed, same)
        run = max(run, contiguous)
    return signed, run


def frequencies(counts: memoryview[int]) -> array[int]:
    """Count all observed positions per Mass, using index zero for the maximum."""
    result = array("I", [0])
    result.extend(counts[i + 1] - counts[i] for i in range(1, len(counts) - 1))
    result[0] = max(result)
    return result


def criterion(t: Contest, r: Candidate, counts: array[int]) -> dict[str, Seq]:
    """Measure only properties of the literal words being proposed."""
    h = t.h
    x = t.inner
    y = r.answer
    w = y[h]
    present = w in x
    infrequent = counts[w] < 100000
    signed, run = matches(x, y, h)
    reflected, back = matches(x[::-1], y, h)
    mass = (Counter(x) & Counter(y)).total() if present else 0
    return {
        "tie": (),
        "cue": (int(present),),
        "rare": (int(present and infrequent),),
        "inside": (int(present and w not in t.outside),),
        "outside": (int(w in t.outside),),
        "whole": (int(present or w in t.outside),),
        "after": (int(h + 1 < len(y) and y[h + 1] in x),),
        "mass": (mass,),
        "signed": (signed,),
        "reverse": (reflected,),
        "run": (run,),
        "back": (back,),
        "column": r.columns,
        "cue_first": (int(present), *r.columns),
        "column_first": (*r.columns, int(present)),
        "top": (int(counts[w] == counts[0]),),
        "frequent": (counts[w],),
        "column_top": (*r.columns, int(counts[w] == counts[0])),
        "column_frequent": (*r.columns, counts[w]),
    }


RULES = (
    "tie",
    "cue",
    "rare",
    "inside",
    "outside",
    "whole",
    "after",
    "mass",
    "signed",
    "reverse",
    "run",
    "back",
    "column",
    "cue_first",
    "column_first",
    "top",
    "frequent",
    "column_top",
    "column_frequent",
)


def winners(t: Contest, counts: array[int]) -> dict[str, Candidate]:
    """Prefer the earlier Tie ranking whenever the new criterion is equal."""
    scores = [criterion(t, r, counts) for r in t.rows]
    return {
        k: t.rows[
            max(range(len(t.rows)), key=lambda i: (scores[i][k], t.rows[i].match))
        ]
        for k in RULES
    }
