"""Reconstruct the evidence for each changed choice before reading any target."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.positions import DATA
from ai.training.revisions.meaning.size.run import key, projection
from ai.training.revisions.meaning.size.trace import relevant

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.meaning.size.trace import Frame, Witness

DIR = DATA / "witnesses"


class Question(NamedTuple):
    """The original visible positions and three recorded choices."""

    x: int
    frame: Frame
    common: int
    ranked: int
    near: int


class Evidence(NamedTuple):
    """Exact support of a competing choice on its strongest observations."""

    matches: int
    pages: int
    total: int
    varied: int


class Claim(NamedTuple):
    """One fixed prediction with sufficient counts to check the comparison."""

    x: int
    common: int
    ranked: int
    near: int
    retained: int
    matches: int
    pages: int
    total: int
    varied: int
    other_matches: int
    other_pages: int
    other_total: int
    other_varied: int

    @property
    def changed(self) -> bool:
        """Both direct answers exist and differ."""
        return self.common != self.ranked

    def validate(self) -> None:
        """Verify coverage, the support ordering and the secondary decision."""
        if (
            len({bool(y) for y in (self.common, self.ranked, self.near, self.retained)})
            != 1
        ):
            raise ValueError("Coverage changed")
        if self.changed:
            better = (self.matches, self.pages) > (self.other_matches, self.other_pages)
            if not (better and 1 <= self.matches <= 4 and 0 <= self.other_matches <= 4):
                raise ValueError("Winning comparison not justified")
            if not (
                1 <= self.pages <= self.total <= self.other_total
                and 1 <= self.other_pages <= self.other_total
            ):
                raise ValueError("Alternative article count mismatch")
        elif any(self[5:]):
            raise ValueError("Unexpected disagreement measurements")
        expected = self.common if self.pages == 1 and self.matches <= 2 else self.ranked
        if self.retained != expected:
            raise ValueError("Wrong retained decision")


def questions(source: Path) -> Iterator[Question]:
    """Pair the unaltered writer replies with five-integer positions only."""
    replies = projection(source / "answers")
    next(replies)
    with (source / "questions").open(encoding="ascii") as stream:
        for q, r in zip(stream, replies, strict=True):
            x, a, b, c, d = map(int, q.split())
            old, _, _, _, common, ranked, near, *_ = map(int, r.split())
            if old != x:
                raise ValueError("Mismatched spelling")
            yield Question(x, (a, b, c, d), common, ranked, near)


def measure(frame: Frame, rows: list[Witness]) -> Evidence:
    """Count an article once even when it has several best matches."""
    articles: set[int] = set()
    pages: set[int] = set()
    exteriors: set[Frame] = set()
    best = -1
    a, b, c, d = frame
    for _, page, i, j, k, last in rows:
        articles.add(page)
        n = (a == i) + (b == j) + (c == k) + (d == last)
        if n < best:
            continue
        if n > best:
            best = n
            pages.clear()
            exteriors.clear()
        pages.add(page)
        exteriors.add((i, j, k, last))
    if best < 0:
        raise ValueError("Empty competing alternative")
    return Evidence(best, len(pages), len(articles), int(len(exteriors) > 1))


def choose(q: Question, data: dict[int, list[Witness]]) -> Claim:
    """Use only the recorded decisions and their observed support."""
    ranked = common = Evidence(0, 0, 0, 0)
    if q.common != q.ranked:
        ranked = measure(q.frame, data[key(q.x, q.ranked)])
        common = measure(q.frame, data[key(q.x, q.common)])
    keep = q.common if ranked.matches in {1, 2} and ranked.pages == 1 else q.ranked
    claim = Claim(q.x, q.common, q.ranked, q.near, keep, *ranked, *common)
    claim.validate()
    return claim


def claims(split: str) -> Iterator[Claim]:
    """Validate each issued record before choosing pairs or scoring targets."""
    with (DIR / f"{split}.claims").open(encoding="ascii") as stream:
        if tuple(next(stream).split()) != Claim._fields:
            raise ValueError("Unexpected claim fields")
        for line in stream:
            claim = Claim(*map(int, line.split()))
            claim.validate()
            yield claim


def issue(split: str) -> None:
    """Write all revised decisions before opening any withheld outcome."""
    batch = list(questions(DATA / split))
    codes = {
        key(q.x, y) for q in batch if q.common != q.ranked for y in (q.common, q.ranked)
    }
    data = relevant(codes)
    DIR.mkdir(parents=True, exist_ok=True)
    with (DIR / f"{split}.claims").open("w", encoding="ascii") as out:
        print(*Claim._fields, file=out)
        for q in batch:
            print(*choose(q, data), file=out)
    print(split, len(batch), "rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    issue(parser.parse_args().split)
