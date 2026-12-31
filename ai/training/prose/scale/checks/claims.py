"""Specify independent literal position checks before a direct training census."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.scale.checks.union import split

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.scale.checks.records import Ballot, Question, Words
    from ai.training.prose.scale.checks.union import Proof


class Claim(NamedTuple):
    """Negative one asks for existence, negative two leaves a quantity unconstrained."""

    n: int
    tag: str
    question: str
    pattern: int
    sites: int
    pages: int
    begin: int = 0


class Contest(NamedTuple):
    """At a common path count actual votes for a rival in each half."""

    n: int
    panel: str
    kind: str
    index: int
    a: int
    b: int
    pooled: int
    complete: int
    hit: int
    six: int


class Claims:
    """Use ordered observations only for verification after every answer is fixed."""

    def __init__(self) -> None:
        """Deduplicate identical position requests across draws and prompts."""
        self.patterns: dict[Words, int] = {}
        self.claims: list[Claim] = []
        self.contests: list[Contest] = []

    def pattern(self, x: Words) -> int:
        """Keep a possible End at the last position, never inside a row."""
        if not x or not x[0] or 0 in x[:-1]:
            raise ValueError("Bad interval")
        return self.patterns.setdefault(x, len(self.patterns))

    def sample(self, q: Question, tag: str, b: Ballot) -> None:
        """Check maximum width, support and placement of the issued proposals."""
        n = q.slot.n
        r = b.record
        if r.width < len(q.prefix):
            longer = self.pattern(q.prefix[-r.width - 1 :])
            self.claims.append(Claim(n, tag, "longer", longer, 0, 0))
        if not r.width:
            return
        c = q.prefix[-r.width :]
        whole, column = b.issued["one"], b.issued["one_col"]
        self.claims.extend(
            (
                Claim(n, tag, "voters", self.pattern(c), r.sites, r.pages),
                Claim(
                    n,
                    tag,
                    "whole",
                    self.pattern(c + whole),
                    r.whole,
                    -2,
                    b.origins[0] - r.width + 1,
                ),
                Claim(n, tag, "first", self.pattern(c + column[:1]), r.first, -2),
                Claim(
                    n,
                    tag,
                    "column",
                    self.pattern(c + column),
                    -1,
                    -2,
                    b.origins[1] - r.width + 1,
                ),
            )
        )

    def _rivals(
        self, q: Question, panel: str, ballots: dict[str, Ballot], *, column: bool
    ) -> None:
        label = "one_col" if column else "one"
        a, b, u = (ballots[k].issued[label] for k in ("a2", "b2", "full"))
        c = q.prefix[-ballots["full"].record.width :]
        kind = "whole"
        at = -1
        active_a = active_b = True
        if column:
            # First pooled step incompatible with both elected paths. The
            # remaining competitor, if only one, still has its own live voters.
            left, right = split(a, u), split(b, u)
            if min(left, right) < 0:
                raise ValueError("Already elected")
            at = max(left, right)
            active_a = left == at
            active_b = right == at
            kind = "third" if left == right else ("leave_a" if active_a else "leave_b")
        use = at + 1 if column else 6
        self.contests.append(
            Contest(
                q.slot.n,
                panel,
                kind,
                at,
                self.pattern(c + a[:use]) if active_a else -1,
                self.pattern(c + b[:use]) if active_b else -1,
                self.pattern(c + u[:use]),
                self.pattern(c + u),
                int(u == q.target[:6]),
                int(len(q.target) >= 6 and q.target[5] != 0),
            )
        )

    def observe(
        self, q: Question, panel: str, i: int, ballots: dict[str, Ballot], proof: Proof
    ) -> None:
        """Select a fixed spread of main openings and every distinct pooled election."""
        if panel == "main" and i % 16 == 0:
            for tag, b in ballots.items():
                self.sample(q, tag, b)
        if proof.novel_whole:
            self._rivals(q, panel, ballots, column=False)
        if proof.novel_column:
            self._rivals(q, panel, ballots, column=True)

    def write(self, out: Path) -> None:
        """Save only integer Masses, positions, counts and matching outcomes."""
        with (out / "queries.txt").open("w", encoding="ascii") as f:
            for pattern in self.patterns:
                print(*pattern, file=f)
        with (out / "claims.tsv").open("w", encoding="ascii") as f:
            for claim in self.claims:
                print(*claim, sep="\t", file=f)
        with (out / "contests.tsv").open("w", encoding="ascii") as f:
            for contest in self.contests:
                print(*contest, sep="\t", file=f)
