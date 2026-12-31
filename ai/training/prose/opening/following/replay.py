"""Recount selected opening ballots directly from the training paragraphs."""

from __future__ import annotations

import argparse
import sys
from array import array
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.opening.following.records import generated
from ai.training.prose.opening.ledger import (
    DATA,
    FRAME,
    PILOT,
    SITE,
    Matrix,
    Stats,
    Text,
    Vote,
    decisions,
    numbers,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import BinaryIO

    from ai.training.prose.opening.following.records import Case
    from ai.training.prose.opening.ledger import Decision, Tokens


def quality(a: Tokens, b: Tokens) -> tuple[bool, int]:
    """Cap the sum of independent matching end lengths at the shorter length."""
    n = min(len(a), len(b))
    if a == b:
        return True, n
    left = next((i for i in range(n) if a[i] != b[i]), n)
    right = next((i for i in range(n) if a[-1 - i] != b[-1 - i]), n)
    return False, min(n, left + right)


def six(t: Tokens) -> Tokens:
    """Preserve an earlier boundary, including an immediate End."""
    return (*t[:6], 0)[:6]


def moving(y: Tokens, raw: Tokens, width: int) -> tuple[int, Tokens]:
    """Locate a complete return on the training side, using negative markers."""
    for j in range(6):
        if raw[j : j + len(y)] == y:
            return j, six((*raw[:j], *range(-width, 0), *raw[j + len(y) :]))
    return 6, six(raw)


class Query(NamedTuple):
    """Flanks and opening width taken from the initial alignment."""

    frame: int
    width: int
    b: int
    c: int
    p: Tokens


class Ballot(NamedTuple):
    """Recomputed eligibility, retention and whole-vote result."""

    original: Stats
    held: Stats
    earliest: int
    match: tuple[bool, int]
    marker: Tokens
    vote: Vote
    supporters: tuple[int, ...]

    def output(self, x: Tokens) -> Tokens:
        """Spell out positions only after counting."""
        return tuple(x[z] if z < 0 else z for z in self.marker)


class Ballots:
    """Examine every stored site in a selected five-position frame."""

    def __init__(self, source: Path, folder: Path) -> None:
        """Use the original frame index and direct paragraph positions."""
        self.matrix = Matrix(folder)
        self.train = Text(source / "links" / "index")
        self.pages = numbers(source / "prose" / "train" / "pages")
        self.stats: Counter[str] = Counter()

    def records(self, q: Query) -> enumerate[tuple[int, int, int, int, int, int]]:
        """Read the original site addresses in physical order."""
        f = FRAME.unpack_from(self.matrix.frames, q.frame * FRAME.size)
        if f[5] or (*q.p[:2], *q.p[-3:]) != f[:5]:
            raise ValueError("Ineligible minimum frame")
        self.stats["minimum_frame_sites"] += f[7]
        start = f[6] * SITE.size
        block = self.matrix.sites[start : start + f[7] * SITE.size]
        return enumerate(SITE.iter_unpack(block), f[6])

    def candidates(self, q: Query) -> Iterator[tuple[int, int, Tokens, Tokens]]:
        """Use literal slice equality, including nonreturns, without a subindex."""
        left, right = q.p[: q.b], q.p[-q.c :]
        text = self.train.text
        for index, (row, cut, w, h, tier, _) in self.records(q):
            if tier or cut - w < q.b + q.c:
                continue
            begin = self.train.starts[row]
            end = begin + cut
            if tuple(text[end - q.c : end]) != right:
                continue
            if tuple(text[begin + w : begin + w + q.b]) != left:
                continue
            y = tuple(text[begin : begin + w]) if h < 6 else ()
            yield index, self.pages[row], y, tuple(text[begin + w : end])

    def pool(self, q: Query) -> tuple[Stats, tuple[bool, int], list[int]]:
        """Count the original group and identify every co-leading alignment."""
        pages: set[int] = set()
        sources: set[int] = set()
        spellings: set[Tokens] = set()
        retained: list[int] = []
        rank = (False, 0)
        total = count = 0
        for index, page, y, span in self.candidates(q):
            total += 1
            pages.add(page)
            if y:
                count += 1
                sources.add(page)
                spellings.add(y)
            candidate = quality(q.p, span)
            if candidate > rank:
                retained.clear()
                rank = candidate
            if candidate == rank:
                retained.append(index)
        if min(len(sources), len(spellings)) < 3:
            raise ValueError("Insufficient independent observations")
        self.stats["eligible_sites"] += total
        self.stats["held_sites"] += len(retained)
        return Stats(total, len(pages), count), rank, retained

    def offers(
        self, q: Query, kept: list[int]
    ) -> tuple[Stats, dict[Tokens, list[int]]]:
        """Recompute every retained training return from its own paragraph."""
        pages: set[int] = set()
        proposals: dict[Tokens, list[int]] = {}
        count = 0
        for i in kept:
            z = self.matrix.site(i)
            row = self.train.row(z.row)
            y = tuple(row[: z.width])
            raw = tuple(row[z.cut : z.cut + 11])
            h, answer = moving(y, raw, q.width)
            if h != z.step:
                raise ValueError(("Wrong training return", i))
            proposals.setdefault(answer, []).append(i)
            count += h < 6
            pages.add(self.pages[z.row])
        return Stats(len(kept), len(pages), count), proposals

    def vote(self, q: Query) -> Ballot:
        """Choose the most common whole reply and keep all its supporters."""
        original, rank, kept = self.pool(q)
        held, proposals = self.offers(q, kept)
        top = max(map(len, proposals.values()))
        ties = [k for k, sites in proposals.items() if len(sites) == top]
        winner = ties[0]
        sites = tuple(proposals[winner])
        self.stats["supporters"] += top
        vote = Vote(top, int(len(ties) > 1), sites[0])
        return Ballot(original, held, kept[0], rank, winner, vote, sites)

    def continuation(self, c: Case, sites: tuple[int, ...]) -> None:
        """Read the six positions after each proposed offset independently."""
        d = c.d
        if d.terminal:
            return
        fixed: list[Tokens] = []
        edge: list[Tokens] = []
        for i in sites:
            z = self.matrix.site(i)
            r = self.train.row(z.row)
            start = z.cut + d.g
            shifted = start + z.width - d.width
            fixed.append(six(tuple(r[start : start + 6])))
            edge.append(six(tuple(r[shifted : shifted + 6])))
        for name, options, votes in (
            ("fixed", fixed, d.fixed_votes),
            ("edge", edge, d.votes),
        ):
            reply, n = Counter(options).most_common(1)[0]
            pool = "pool_fixed" if name == "fixed" else "pool"
            if n != votes or c.replies[pool] != reply or c.replies[name] != options[0]:
                raise ValueError(("Different continuation", name, d.number))


def first_returns(m: Matrix, path: Path) -> Iterator[Decision]:
    """Identify each distinct target address in the original order."""
    seen: set[tuple[int, int, int]] = set()
    for d in decisions(path):
        h = m.site(d.move.index).step
        place = d.row, d.cut + h, d.width
        if h != 6 and place not in seen:
            seen.add(place)
            yield d


def original(ballots: Ballots, d: Decision, c: Case, prefix: Tokens) -> Ballot:
    """Compare a fresh count with both the original ledger and generated record."""
    q = Query(d.frame, d.width, d.left, d.right, prefix[d.width :])
    result = ballots.vote(q)
    if (
        result.original != d.original
        or result.held != d.retained
        or result.vote != d.move
        or result.match != (bool(d.exact), d.length)
        or result.earliest != d.first
    ):
        raise ValueError(("Original vote differs", d.number))
    voter = ballots.matrix.site(result.vote.index)
    x = prefix[: d.width]
    block = result.output(x)
    if voter.step + d.width > 6:
        block = (*block, *x[6 - voter.step :])
    t = c.d
    if (
        t.number != d.number
        or (t.row, t.cut, t.width) != (d.row, d.cut, d.width)
        or (t.support, t.tie, t.site) != result.vote
        or (t.h, t.y) != (voter.step, voter.width)
        or c.block != block
    ):
        raise ValueError(("Generated block differs", d.number))
    return result


def live_requests(folder: Path) -> Iterator[tuple[Tokens, Tokens]]:
    """Recover the same generated prompts that triggered fresh live switches."""
    with (
        (folder / "beyond.requests").open(encoding="ascii") as p,
        (folder / "beyond.live").open(encoding="ascii") as f,
    ):
        for line, data in zip(p, f, strict=True):
            if data.startswith("1 "):
                ids = tuple(map(int, line.split()))
                yield ids[3:], tuple(map(int, data.split()))


def restarts(ballots: Ballots, folder: Path) -> None:
    """Recount the ballot behind every switched second decision."""
    requests = list(live_requests(folder))
    wanted = {(*p[v[2] : v[2] + 2], *p[-3:]) for p, v in requests}
    frame = {
        f[:5]: i
        for i, f in enumerate(FRAME.iter_unpack(ballots.matrix.frames))
        if f[:5] in wanted
    }
    ballots.stats["active_restarts"] = len(requests)
    for p, v in requests:
        x, rest = p[: v[2]], p[v[2] :]
        q = Query(frame[(*rest[:2], *rest[-3:])], len(x), v[3], v[4], rest)
        result = ballots.vote(q)
        first = ballots.matrix.site(result.vote.index)
        absolute = ballots.train.starts[first.row] + first.cut - 1
        proposal = result.output(x)
        if (
            result.match[1] != v[1]
            or (first.step, result.vote.votes, result.vote.tie) != v[5:8]
            or (absolute, first.width) != v[8:10]
            or (*proposal, *([0] * (6 - len(proposal)))) != v[10:16]
        ):
            raise ValueError("Restart differs")
        ballots.stats["return_restarts"] += first.step < 6


def verify(source: Path, base: Path, split: str, out: BinaryIO) -> Counter[str]:
    """Rebuild supporting addresses without reading any reference after a cut."""
    b = Ballots(source, base)
    target = Text(source / "prose" / split)
    records = first_returns(b.matrix, base / f"{split}.votes")
    folder = base / "following" / split
    edge = generated(folder, "edge")
    beyond = generated(folder, "beyond")
    for d, short, full in zip(records, edge, beyond, strict=True):
        visible = tuple(target.row(d.row, d.cut))
        vote = original(b, d, full, visible)
        if short.d.number != d.number or short.block != full.block[: short.d.g]:
            raise ValueError("Different edge view")
        b.continuation(short, vote.supporters)
        b.continuation(full, vote.supporters)
        array("I", [d.number, len(vote.supporters), *vote.supporters]).tofile(out)
        b.stats["original_votes"] += 1
        if not b.stats["original_votes"] % 5000:
            print("Checked", b.stats["original_votes"], file=sys.stderr)
    b.stats["initial_supporters"] = b.stats["supporters"]
    restarts(b, folder)
    return b.stats


def run(source: Path, base: Path, split: str) -> None:
    """Publish only after every check succeeds."""
    folder = base / "following" / split
    with TemporaryDirectory(dir=folder) as temp:
        path = Path(temp) / "supporters"
        with path.open("wb") as out:
            counts = verify(source, base, split, out)
        path.replace(folder / path.name)
    with (folder / "replay").open("w", encoding="ascii") as f:
        for name, value in sorted(counts.items()):
            print(name, value, file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot data are development only")
    run(
        PILOT if args.pilot else ROOT,
        DATA / "pilot" if args.pilot else DATA,
        args.split,
    )
