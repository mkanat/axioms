"""Compare changing a particular repetition with keeping its donor spelling."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from .contrast import Claim
from .score import Author, Pair, screens
from .sites import Corpus

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .score import Key


class Decision(NamedTuple):
    """Proposal and comparable author position, possibly just after End."""

    claim: Claim
    article: int
    clear: bool
    initial: bool
    prior: bool
    target: int | None


def decode(fields: list[str]) -> Claim:
    """Read one unscored placement and verify every offset."""
    i, donor, period, view, known, p, k, extra, x, y, n, moving, fixed, earlier = fields
    claim = Claim(
        int(i),
        donor,
        period,
        view,
        int(known),
        int(p),
        int(k),
        int(extra),
        int(x),
        int(y),
        int(n),
        int(moving),
        int(fixed),
        earlier,
    )
    validate(claim)
    return claim


def validate(claim: Claim) -> None:
    """Reject invalid intervals before measuring any outcome."""
    valid_pair = claim.x != claim.y and min(claim.x, claim.y) > 0
    valid_position = 1 <= claim.extra <= 6 and claim.extra <= claim.k < 12 + claim.extra
    if (
        not valid_pair
        or not valid_position
        or (claim.k >= 6) != (claim.interval == "outside")
        or not 0 <= claim.moves <= claim.others
        or not 0 <= claim.stays <= claim.others
    ):
        raise ValueError(f"Inconsistent proposal for {claim.request}")


def decisions(a: Author) -> Iterator[Decision]:
    """Look up the author at exactly the position chosen by the training donors."""
    c = a.c
    last: dict[Key, int] = {}
    with (c.work / "claims.tsv").open(encoding="utf-8") as source:
        reader = csv.reader(source, delimiter="\t")
        if tuple(next(reader)) != Claim._fields:
            raise ValueError("Different fields in position table")
        for row in reader:
            claim = decode(row)
            key = claim.donor, claim.interval, claim.view
            if claim.request <= last.get(key, -1):
                raise ValueError("Duplicate or out-of-order placement")
            last[key] = claim.request
            written = tuple(map(int, claim.earlier.split()))
            if (
                len(written) != claim.k
                or not all(written)
                or written[claim.extra - 1] != claim.x
            ):
                raise ValueError("Incorrect earlier words")
            op = c.opening(claim.request)
            first = op.p + 1
            answer = first + claim.k
            end = c.starts[op.row + 1] - 1
            target = c.text[answer] if answer <= end else None
            earlier = tuple(c.text[first : min(answer, end)])
            yield Decision(
                claim,
                a.pages[op.row],
                a.clear(op.row),
                earlier[: claim.extra] == written[: claim.extra],
                earlier == written,
                target,
            )


class Effects:
    """Keep the number selected and the number scoreable distinct."""

    def __init__(self, author: Author, alnum: set[int]) -> None:
        """Keep first choices independent of author availability and support."""
        self.author = author
        self.alnum = alnum
        self.last: dict[Key, int] = {}
        self.counts: Counter[Key] = Counter()
        self.pairs: dict[Key, Pair] = defaultdict(Pair)

    def groups(self, d: Decision, question: Key) -> list[str]:
        """Apply all outcome screens only after the proposal is fixed."""
        c = d.claim
        groups = screens(self.author, self.alnum, c.x, c.y, d.target or 0)
        if d.article != self.last.get(question):
            self.last[question] = d.article
            groups.append("first")
        if d.clear:
            groups.append("clear")
        if c.known:
            groups.append("known")
        if d.initial:
            groups.append("initial")
        if d.prior:
            groups.append("prior")
        return groups

    def add(self, d: Decision) -> None:
        """Count the donor's Y and changed X at the same authored position."""
        c = d.claim
        question = (c.donor, c.interval, c.view)
        groups = self.groups(d, question)
        for minimum in (1, 2):
            for evidence in ("all", c.category(minimum)):
                for g in groups:
                    key = (*question, str(minimum), evidence, g)
                    self.counts[key] += 1
                    if d.target is not None:
                        self.pairs[key].add(
                            d.article,
                            old=d.target == c.y,
                            new=d.target == c.x,
                            changed=True,
                        )

    def save(self) -> None:
        """Save only groups with at least one designated future position."""
        dest = self.author.c.work / "further.tsv"
        with dest.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(
                [
                    "donor",
                    "interval",
                    "view",
                    "articles",
                    "evidence",
                    "group",
                    "selected",
                    "available",
                    "pages",
                    "changed",
                    "y",
                    "x",
                    "gain",
                    "loss",
                    "up",
                    "down",
                    "max",
                    "min",
                ]
            )
            for key in sorted(self.counts):
                values = [self.counts[key], *self.pairs[key].counts()]
                if values[0] < values[1] or values[1] != values[3]:
                    raise ValueError(f"Bad eligibility or change count for {key}")
                writer.writerow([*key, *values])
                if key[:4] == ("donor", "outside", "raw", "1") and key[-1] == "all":
                    print(key[4], *values)


def score(c: Corpus) -> None:
    """Require a filed set of proposals before opening the author tables."""
    a = Author(c)
    requests = list(decisions(a))
    effects = Effects(
        a, a.alnum({w for r in requests for w in (r.claim.x, r.claim.y, r.target or 0)})
    )
    for request in requests:
        effects.add(request)
    effects.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=("pilot", "dev", "test"))
    score(Corpus(parser.parse_args().name))
