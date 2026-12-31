"""Verify the original and moved whole votes on every panel page from text."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import batched, starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.descriptions.lookup import Descriptions, Introductions
from ai.training.descriptions.checks.reading.inputs import DATA, Proposal, inside

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.descriptions.checks.reading.draw import Page


class Move(NamedTuple):
    """One professed correspondence between two positions in two passages."""

    x: int
    y: int
    d: int
    w: int
    v: int
    left: int
    right: int

    def replace(
        self, prompt: list[str], paragraph: list[str], short: list[str]
    ) -> None:
        """Check both ends and the earlier occurrence before changing the short row."""
        x = prompt[self.x : self.x + self.w]
        y = paragraph[self.y : self.y + self.v]
        if (
            len(x) != self.w
            or len(y) != self.v
            or not 1 <= self.w <= 5
            or not 1 <= self.v <= 5
        ):
            raise ValueError("Invalid widths")
        if (
            x[0] == y[0]
            or x[-1] == y[-1]
            or y != short[self.d : self.d + self.v]
            or inside(" ".join(x), " ".join(paragraph))
            or inside(" ".join(y), " ".join(prompt))
        ):
            raise ValueError("Unsupported pair of Collections")
        left = run(prompt[: self.x][::-1], paragraph[: self.y][::-1])
        right = run(prompt[self.x + self.w :], paragraph[self.y + self.v :])
        if (
            (left, right) != (self.left, self.right)
            or not min(left, right)
            or left + right < 4
        ):
            raise ValueError("Incorrect boundaries")
        short[self.d : self.d + self.v] = x


def run(a: list[str], b: list[str]) -> int:
    """Count successive agreements, including one coincident boundary."""
    for j, (x, y) in enumerate(zip(a, b, strict=False)):
        if x != y:
            return j
    return min(len(a), len(b)) + int(len(a) == len(b))


class Site(NamedTuple):
    """A training site reported as supporting a possible whole answer."""

    ordinal: int
    page: int
    start: int
    earlier: int
    width: int
    extra: int
    reversible: int
    moves: tuple[Move, ...]

    @classmethod
    def parse(cls, line: bytes) -> Site:
        """Check integer layout and non-overlapping positions in the three rows."""
        fields = list(map(int, line.split()))
        a, b, c, d, e, f, g, n, *pairs = fields
        if min(fields) < 0 or len(pairs) != 7 * n or not e or g > 1:
            raise ValueError("Invalid trace")
        moves = tuple(starmap(Move, batched(pairs, 7)))
        if moves != tuple(sorted(moves, key=lambda x: x.d)):
            raise ValueError("Unordered movements")
        for spans in (
            [(m.x, m.w) for m in moves],
            [(m.y, m.v) for m in moves],
            [(m.d, m.v) for m in moves],
        ):
            indices = [i for start, size in spans for i in range(start, start + size)]
            if len(indices) != len(set(indices)):
                raise ValueError("Overlapping movements")
        return cls(a, b, c, d, e, f, g, moves)

    def answer(self, prompt: str, paragraph: str, short: str) -> str:
        """Visit the rightmost change first so all earlier coordinates stay valid."""
        x, y, t = (
            prompt.casefold().split(),
            paragraph.casefold().split(),
            short.casefold().split(),
        )
        if (
            self.start + self.width > len(x)
            or x[self.start : self.start + self.width]
            != y[self.earlier : self.earlier + self.width]
        ):
            raise ValueError("Missing match at stated offsets")
        a, b = self.start, self.earlier
        neighbors = (*range(-16, 0), *range(self.width, self.width + 16))
        extra = (a == b) + (len(x) - a == len(y) - b)
        extra += sum(
            x[a + j] == y[b + j]
            for j in neighbors
            if 0 <= a + j < len(x) and 0 <= b + j < len(y)
        )
        if self.extra != extra:
            raise ValueError("Incorrect extra agreement")
        for step in reversed(self.moves):
            step.replace(x, y, t)
        return " ".join(t)


def verify(
    item: Page, sites: Sequence[Site], prose: Introductions, labels: Descriptions
) -> tuple[str, ...]:
    """Recover both winning descriptions after and before the exchange."""
    answers = item.options
    if not sites:
        if len({answers[k] for k in ("donor", "shared", "repeated")}) != 1:
            raise ValueError("No observed site for a reported change")
        return ("no_site",)
    if len({s.page for s in sites}) != len(sites) or list(sites) != sorted(
        sites, key=lambda s: (-s.width, -s.extra, s.page)
    ):
        raise ValueError("Unexpected vote order or duplicate training page")
    eligible = [s for s in sites if s.width == sites[0].width]
    old = [labels.text(s.page).casefold() for s in eligible]
    new = [
        s.answer(item.article.text, prose.text(s.page), name)
        for s, name in zip(eligible, old, strict=True)
    ]
    shared = Counter(old).most_common(1)[0][0]
    repeated, votes = Counter(new).most_common(1)[0]
    winner = new.index(repeated)
    for role, value in (
        ("donor", old[winner]),
        ("shared", shared),
        ("repeated", repeated),
    ):
        if Proposal("end", value) != answers[role]:
            raise ValueError((role, item.article.index, "Different winning text"))
    site = eligible[winner]
    if not site.moves:
        return ("no_transfer",)
    return (
        "several" if len(site.moves) > 1 else "one",
        "unequal" if any(m.w != m.v for m in site.moves) else "equal",
        "reverse" if site.reversible else "one_way",
        "supported" if votes > 1 else "single_vote",
    )


def check(split: str, pages: Sequence[Page], base: Path = DATA) -> list[Page]:
    """Only retain evidence for enrolled pages. Identities stay out of the cards."""
    sources = {str(p.article.index).encode() for p in pages}
    votes: dict[int, list[Site]] = defaultdict(list)
    with (base / "write" / f"{split}.evidence.tsv").open("rb") as stream:
        for line in stream:
            if line.partition(b"\t")[0] in sources:
                site = Site.parse(line)
                votes[site.ordinal].append(site)
    with (
        Introductions("train", base) as prose,
        Descriptions("train", base) as labels,
    ):
        return [
            item._replace(tags=verify(item, votes[item.article.index], prose, labels))
            for item in pages
        ]
