"""Read the original held-out words and reconstruct replies from training rows."""

from __future__ import annotations

import csv
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.single.checks.literal import (
    INDEX,
    LEADS,
    ONE,
    ORIGINAL,
    ROOT,
    STUDY,
    WORK,
    ints,
    reply,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.single.checks.literal import Words

ARTICLES = ROOT / "articles"
STRUCTURE = STUDY / "structure"
type Record = dict[str, str]


class Page(NamedTuple):
    """One lead with its page ID and the original article exposure flag."""

    number: int
    page: int
    clear: bool
    tokens: Words


def pages(split: str, ids: dict[str, int]) -> Iterator[Page]:
    """Identify the lead by the start of its article in the full-text files."""
    with (ARTICLES / f"overlap/{split}.tsv").open(encoding="ascii") as f:
        flagged = {
            int(r)
            for r, width, whole, *_ in map(str.split, f)
            if int(width) >= 32 or whole == "1"
        }
    with (
        (ARTICLES / f"{split}.pages").open(encoding="utf-8") as articles,
        (LEADS / f"{split}.txt").open(encoding="utf-8") as leads,
        (LEADS / f"{split}.ids").open(encoding="ascii") as identifiers,
    ):
        for i, (article, line, ident) in enumerate(
            zip(articles, leads, identifiers, strict=True)
        ):
            key, start, _ = article.split("\t", 2)
            if int(key) != int(ident):
                raise ValueError("Changed page order")
            yield Page(
                i,
                int(key),
                int(start) not in flagged,
                tuple(ids[w] for w in line.casefold().split()),
            )


def vocabulary(split: str) -> tuple[list[str], dict[str, int], set[int]]:
    """Check novel spellings against every training vocabulary, including bodies."""
    with (INDEX / "words").open(encoding="utf-8") as f:
        words = [s.rstrip("\n") for s in f]
    with (ORIGINAL / f"{split}.new").open(encoding="utf-8") as f:
        added = [s.rstrip("\n") for s in f]
    words.extend(added)
    ids = {word: i for i, word in enumerate(words)}
    if len(ids) != len(words) or ids.get("") != 0:
        raise ValueError("Nonunique word table")
    unseen = set(added)
    for part in range(4):
        with (ARTICLES / f"index/{part:02}/words").open(encoding="utf-8") as f:
            unseen.difference_update(s.rstrip("\n") for s in f)
    return words, ids, {ids[s] for s in unseen}


def flags(split: str) -> dict[Words, tuple[bool, bool]]:
    """Read the two previously checked searches for X and the author's six."""
    found = {}
    with (ORIGINAL / f"{split}.seen").open(encoding="ascii") as f:
        for line in f:
            lead, _, paragraph, _, *mass = map(int, line.split())
            found[tuple(mass)] = lead >= 0, paragraph >= 0
    return found


def matching(a: Words, b: Words) -> int:
    """Find how many positions agree at both ends, counting each at most once."""
    n = min(len(a), len(b))
    left = next((i for i in range(n) if a[i] != b[i]), n)
    right = next((i for i in range(n) if a[-1 - i] != b[-1 - i]), n)
    return min(left + right, n)


class Donor(NamedTuple):
    """Recover the contributing training page and contents with and without X."""

    row: int
    cut: int
    y: Words
    before: Words
    delay: int
    plain: Words
    changed: Words

    @classmethod
    def recover(cls, site: tuple[int, int, int, int], line: Words, x: Words) -> Donor:
        """Find the first full return in training, even when it ends after position six."""
        row, cut, width, delay = site
        y = line[:width]
        step = next((j for j in range(6) if line[cut + j : cut + j + width] == y), 6)
        if step != delay:
            raise ValueError("Changed return location")
        plain = reply(line, cut)
        suffix = line[cut:]
        if delay < 6:
            suffix = (*suffix[:delay], *x, *suffix[delay + width :])
        return cls(row, cut, y, line[width:cut], delay, plain, suffix[:6])


class Aligned(NamedTuple):
    """Read only fixed votes on the current pair of origins."""

    x: Words
    length: int
    exact: bool
    site: Donor
    literal: Donor
    reverse: Words
    votes: int
    tied: bool
    present: bool
    literal_tied: bool

    def moving(self) -> bool:
        """Include returns starting anywhere in the six positions."""
        return self.site.delay < 6


class Turn(NamedTuple):
    """Keep the reference and all analytical flags separate from reply recovery."""

    page: Page
    cut: int
    width: int
    sites: int
    tied: bool
    prior: bool
    new: bool
    one: Words
    aligned: Aligned | None
    truth: Words


class Materials:
    """Use the same immutable decisions with a fresh reading of their sources."""

    def __init__(self, split: str) -> None:
        """Open the needed ledgers without using the parent's derived files."""
        self.split = split
        self.words, self.ids, self.unfamiliar = vocabulary(split)
        self.seen = flags(split)
        self.raw = ints(INDEX / "text")
        self.old_size = (INDEX / "counts").stat().st_size // 4 - 1
        self.starts = ints(INDEX / "starts")
        self.sites = ints(ORIGINAL / "sites")
        self.one = ints(ONE / f"{split}.one")
        self.reverse = ints(WORK / f"{split}.reverse")

    def donor(self, s: Record, field: str, start: Words) -> Donor:
        """Check the winning address against the original training positions."""
        _, _, origin, h = map(int, s[field + "_vote"].split())
        r, q, v, at = self.sites[4 * origin : 4 * origin + 4]
        if at != h:
            raise ValueError("Wrong training site")
        y = tuple(self.raw[self.starts[r] : self.starts[r + 1]])
        w = int(s["w"])
        z = Donor.recover((r, q, v, h), y, start[:w])
        b, c = int(s["b"]), int(s["c"])
        p = start[w:]
        if (
            z.before[:b] != p[:b]
            or z.before[-c:] != p[-c:]
            or matching(z.before, p) != int(s["matched"])
            or (z.before == p) != (s["exact"] == "1")
        ):
            raise ValueError("Changed interior")
        return z

    def restored(self) -> Iterator[tuple[int, Words, Aligned]]:
        """Decode each forecast independently of the compact response stream."""
        with (
            (STRUCTURE / f"{self.split}.exact.tsv").open(encoding="ascii") as ledger,
            (STRUCTURE / f"{self.split}.replay").open(encoding="ascii") as search,
            (ORIGINAL / f"{self.split}.requests").open(encoding="ascii") as prompts,
        ):
            records = csv.DictReader(ledger, delimiter="\t")
            for record, seen, line, origin in zip(
                records, search, prompts, self.reverse, strict=True
            ):
                r, q, *rest = map(int, line.split())
                start = tuple(rest[:q])
                if r != int(record["row"]) or q != int(record["cut"]):
                    raise ValueError("Different requests")
                source = self.donor(record, "move", start)
                raw = self.donor(record, "literal", start)
                for name, z in (
                    ("literal", raw.plain),
                    ("after", raw.changed),
                    ("move", source.changed),
                ):
                    if tuple(map(int, record[name].split())) != z:
                        raise ValueError(("Different reply", name, r, q))
                votes, tied, *_ = map(int, record["move_vote"].split())
                exact = record["exact"] == "1"
                present = int(seen.split()[0]) >= 0
                if exact and not present:
                    raise ValueError("Training match omitted by search")
                yield (
                    r,
                    start,
                    Aligned(
                        start[: int(record["w"])],
                        int(record["matched"]),
                        exact,
                        source,
                        raw,
                        reply(self.raw, origin + 1),
                        votes,
                        bool(tied),
                        present,
                        record["literal_vote"].split()[1] == "1",
                    ),
                )

    def suffix(self, words: Words, q: int, width: int, origin: int) -> Words:
        """Verify the chosen literal source against the actual visible lead."""
        if not width:
            if origin or words[q - 1] < self.old_size:
                raise ValueError("Unexpected abstention")
            return ()
        if (
            width > q
            or not origin
            or tuple(self.raw[origin - width + 1 : origin + 1]) != words[q - width : q]
            or (q > width and self.raw[origin - width] == words[q - width - 1])
        ):
            raise ValueError("Incorrect suffix alignment")
        return reply(self.raw, origin + 1)

    def turns(self) -> Iterator[Turn]:
        """Merge ordered ledgers on raw rows and cuts from left to right."""
        records = self.restored()
        next_one = next(records, None)
        i = 0
        for page in pages(self.split, self.ids):
            line = (*page.tokens, 0)
            prior = False
            for q in range(1, len(line)):
                w, n, _, origin, _, _, _, tie = self.one[i : i + 8]
                prior = prior or w >= 32
                answer = line[q : q + 6]
                new = 0 not in answer and self.one[i + 48] < 6
                aligned = None
                if next_one and page.number == next_one[0] and q == len(next_one[1]):
                    if next_one[1] != line[:q]:
                        raise ValueError("Changed opening")
                    aligned = next_one[2]
                    if 0 not in answer and self.seen[answer][0] == new:
                        raise ValueError("Disagreeing introduction lookups")
                    next_one = next(records, None)
                yield Turn(
                    page,
                    q,
                    w,
                    n,
                    bool(tie & 1),
                    prior,
                    new,
                    self.suffix(line, q, w, origin),
                    aligned,
                    answer,
                )
                i += 8
        if next_one or i != len(self.one):
            raise ValueError("Different ledger lengths")
