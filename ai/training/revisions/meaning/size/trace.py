"""Trace only changes to the page-count choice, after scoring the visibility check."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.positions import ROW
from ai.training.revisions.meaning.size.reveal import NONE, draws
from ai.training.revisions.meaning.size.run import (
    DEV,
    DIR,
    TRAIN,
    Inventory,
    Sample,
    key,
)
from ai.training.revisions.meaning.size.score import targets

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.revisions.meaning.size.score import Target

type Frame = tuple[int, int, int, int]


class Request(NamedTuple):
    """One different choice, with the two original exchange keys and exterior words."""

    question: int
    plain: int
    ranked: int
    frame: Frame
    plain_key: int
    ranked_key: int


def requests(sample: Sample) -> Iterator[Request]:
    """Use only the already-issued questions and two already-issued answers."""
    with (
        (DEV / "questions").open(encoding="ascii") as left,
        (DIR / (sample.name + ".visible")).open(encoding="ascii") as right,
    ):
        next(right)
        for i, (q, row) in enumerate(zip(left, right, strict=True)):
            x, a, b, c, d = map(int, q.split())
            original, _, _, _, plain, ranked, *_ = map(int, row.split())
            if x != original or bool(plain) != bool(ranked):
                raise ValueError("Mismatched question or coverage")
            if plain != ranked:
                yield Request(
                    i, plain, ranked, (a, b, c, d), key(x, plain), key(x, ranked)
                )


class Witness(NamedTuple):
    """A supporting edit with its page draw."""

    bucket: int
    page: int
    left: int
    inner_left: int
    inner_right: int
    right: int


def relevant(pairs: set[int]) -> dict[int, list[Witness]]:
    """Collect all witnesses for any comparison before checking the draw."""
    data = Inventory(TRAIN)
    out: dict[int, list[Witness]] = defaultdict(list)
    with data.rows:
        records = ROW.iter_unpack(data.rows)
        for record, code, which in zip(records, data.keys, data.labels, strict=True):
            if code in pairs:
                page, _, _, a, b, c, d, _, _ = record
                if not (a and b and c and d):
                    raise ValueError("Missing original position")
                out[code].append(Witness(which, page, a, b, c, d))
    if out.keys() != pairs:
        raise ValueError("Unavailable proposed alternative")
    return out


class Support(NamedTuple):
    """Best simultaneous matches and article count among visible witnesses only."""

    best: int
    pages: int


def support(frame: Frame, readings: Iterable[Witness]) -> Support:
    """Unknown words are numbered zero and cannot match any original word."""
    a, b, c, d = frame
    best = 0
    pages: set[int] = set()
    for _, p, i, j, k, last in readings:
        n = (a == i) + (b == j) + (c == k) + (d == last)
        if n >= best:
            if n > best:
                best = n
                pages.clear()
            pages.add(p)
    return Support(best, len(pages))


def groups(proposal: Support, other: Support) -> Iterator[tuple[str, str]]:
    """Partition by the evidence that put the replacement ahead of the usual one."""
    if proposal.best == 0 or proposal.pages == 0 or proposal <= other:
        raise ValueError("Missing winning observation")
    matches = str(proposal.best)
    pages = "one" if proposal.pages == 1 else "more"
    yield "all", "all"
    yield "matches", matches
    yield "pages", pages
    yield "both", f"{matches}_{pages}"
    yield "visible", "seen" if other.pages else "unseen"
    yield "comparison", "equal" if proposal.best == other.best else "more"


@dataclass(slots=True)
class Tally:
    """Retain gains, losses, ties and changes aggregated by page and source."""

    n: int = 0
    gain: int = 0
    loss: int = 0
    pages: Counter[int] = field(default_factory=Counter)
    terms: Counter[str] = field(default_factory=Counter)

    def add(self, request: Request, target: Target) -> None:
        """Neither alternative correct contributes a tie."""
        change = int(request.ranked == target.y) - int(request.plain == target.y)
        self.n += 1
        self.gain += change > 0
        self.loss += change < 0
        self.pages[target.page] += change
        self.terms[target.word] += change

    def values(self) -> list[int]:
        """Summarize positive and negative differences within this cell."""
        return [
            self.n,
            self.gain,
            self.loss,
            self.n - self.gain - self.loss,
            sum(x > 0 for x in self.pages.values()),
            sum(x < 0 for x in self.pages.values()),
            sum(x > 0 for x in self.terms.values()),
            sum(x < 0 for x in self.terms.values()),
        ]


def expected() -> dict[Sample, list[int]]:
    """Use the main check as a checksum on every resulting row total."""
    rows: dict[Sample, list[int]] = {}
    with (DIR / "exposure").open(encoding="ascii") as stream:
        labels = next(stream).split()
        offset = labels.index("ranked_up")
        for line in stream:
            fields = line.split()
            if fields[2] == "all":
                draw = Sample(int(fields[0]), int(fields[1]))
                rows[draw] = list(map(int, fields[offset : offset + 6]))
    return rows


def trial(
    sample: Sample,
    data: dict[int, list[Witness]],
    held: list[Target],
    totals: list[int],
) -> Iterator[str]:
    """Recalculate support for every changed choice in one fixed draw."""
    tallies: dict[tuple[str, str], Tally] = defaultdict(Tally)
    visible: dict[int, list[Witness]] = {}
    buckets = sample.buckets
    for request in requests(sample):
        for code in (request.plain_key, request.ranked_key):
            if code not in visible:
                visible[code] = [item for item in data[code] if item.bucket in buckets]
        first = support(request.frame, visible[request.ranked_key])
        second = support(request.frame, visible[request.plain_key])
        for group in groups(first, second):
            tallies[group].add(request, held[request.question])
    n, up, down, _, *signs = tallies[("all", "all")].values()
    if [up, down, *signs] != totals:
        raise ValueError("Different outcomes from the original visibility check")
    for category in ("matches", "pages", "both", "visible", "comparison"):
        subset = [v for (group, _), v in tallies.items() if group == category]
        if (
            sum(v.n for v in subset),
            sum(v.gain for v in subset),
            sum(v.loss for v in subset),
        ) != (n, up, down):
            raise ValueError("Subgroups fail to partition the observations")
    for (category, label), tally in sorted(tallies.items()):
        counts = " ".join(map(str, tally.values()))
        yield f"{sample.group} {sample.width} {category} {label} {counts}"


def report() -> str:
    """Each comparison is already scored, trace the evidence of a disagreement."""
    needed: set[int] = set()
    for draw in draws():
        for row in requests(draw):
            needed.update((row.plain_key, row.ranked_key))
    data = relevant(needed)
    held = targets()
    totals = expected()
    records = [
        "block buckets group value n gain loss neither pages_up pages_down terms_up terms_down"
    ]
    for draw in draws():
        if draw != NONE:
            records.extend(trial(draw, data, held, totals[draw]))
    return "\n".join(records) + "\n"


if __name__ == "__main__":
    (DIR / "disagreements").write_text(report(), encoding="ascii")
