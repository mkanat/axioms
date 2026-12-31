"""Recover reference opportunities and paired counts strictly after writing."""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.partners.records import MISSING, Followers, integers

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.records import Panel


class Case(NamedTuple):
    """Held-out evidence, including which rules offered the author's Masses."""

    words: Words
    page: int
    letters: bool
    unknown: bool
    new: bool
    clear: bool
    six_seen: bool
    offered: int
    offered_six: int
    frequency: int


class References:
    """Read the author and exposure tables only from this reporting process."""

    def __init__(self, base: Path, split: str) -> None:
        """Map each cut back into the correct paragraph."""
        data = base / "prose"
        root = data / split
        self.followers = Followers(data / "partners")
        self.text = integers(root / "text")
        self.pages = integers(root / "pages")
        self.starts = integers(root / "starts")
        self.cuts = [v - i - 2 for i, v in enumerate(self.starts)]
        self.letters = (root / "letters").read_bytes()
        self.overlap = integers(data / "overlap" / f"{split}.rows")
        self.six = integers(data / "overlap" / f"{split}.six")
        if (
            len(self.overlap) != len(self.pages) * 2
            or len(self.six) != self.cuts[-1]
            or self.starts[-1] != len(self.text)
        ):
            raise ValueError("Unfinished exposure tables")

    def recover(self, p: Panel) -> Case:
        """Check the actual next Mass and the ceiling of each set of choices."""
        i = bisect_right(self.cuts, p.number) - 1
        pos = p.number + i + 2
        if self.text[pos] != p.x or self.text[pos - 1] != p.left:
            raise ValueError("Request outside its opening")
        word = self.text[pos + 1]
        actual = tuple(self.text[pos + 1 : min(pos + 7, self.starts[i + 1])])
        actual += (0,) * (6 - len(actual))
        first = whole = 0
        for d, bits in zip(p.donors, p.members, strict=True):
            if d.words[0] == word:
                first |= bits
                if d.words == actual:
                    whole |= bits
        witness = self.six[p.number]
        if (actual[-1] == 0) != (witness == MISSING[0]) or (
            whole and actual[-1] and not witness
        ):
            raise ValueError("Inconsistent six-Mass availability")
        starts = self.followers.starts
        return Case(
            actual,
            self.pages[i],
            bool(self.letters[word]),
            word >= len(starts) - 1,
            not self.followers.has(p.x, word),
            not (self.overlap[2 * i] or self.overlap[2 * i + 1]),
            0 < witness < MISSING[0],
            first,
            whole,
            starts[p.x + 1] - starts[p.x],
        )


@dataclass(slots=True)
class Counts:
    """Coverage, possible recoveries and achieved recoveries on activated cuts."""

    n: int = 0
    pages: int = 0
    tied: int = 0
    multiform: int = 0
    new_offers: int = 0
    first_available: int = 0
    first: int = 0
    letters: int = 0
    letter_hits: int = 0
    end: int = 0
    end_hits: int = 0
    unknown: int = 0
    new: int = 0
    new_hits: int = 0
    new_letters: int = 0
    new_letter_hits: int = 0
    new_available: int = 0
    n2: int = 0
    two: int = 0
    n3: int = 0
    three: int = 0
    n6: int = 0
    seen6: int = 0
    six_available: int = 0
    six: int = 0
    full: int = 0
    previous: int = -1

    def add(self, t: Case, w: Words, bit: int, flags: int) -> None:
        """Count the first choice including End and longer runs of real tokens."""
        if w == MISSING:
            return
        self.n += 1
        self.pages += self.previous != t.page
        self.previous = t.page
        if flags & 16:
            self.tied = -1
        else:
            self.tied += bool(flags & 1)
        if flags & 8:
            self.multiform = -1
        else:
            self.multiform += bool(flags & 2)
        self.new_offers += bool(flags & 4)
        if not bit:
            # The literal controls have no earlier-slot membership bits.
            self.first_available = self.new_available = self.six_available = -1
        first = w[0] == t.words[0]
        full = w == t.words
        self.first_available += bool(t.offered & bit)
        self.first += first
        self.letters += t.letters
        self.letter_hits += t.letters and first
        self.end += not t.words[0]
        self.end_hits += not t.words[0] and first
        self.unknown += t.unknown
        if t.new:
            self.new += 1
            self.new_hits += first
            self.new_letters += t.letters
            self.new_letter_hits += t.letters and first
            self.new_available += bool(t.offered & bit)
        if t.words[1]:
            self.n2 += 1
            self.two += first and w[1] == t.words[1]
        if t.words[2]:
            self.n3 += 1
            self.three += first and w[1:3] == t.words[1:3]
        if t.words[5]:
            self.n6 += 1
            self.seen6 += t.six_seen
            self.six_available += bool(t.offered_six & bit)
            self.six += full
        self.full += full

    def columns(self) -> dict[str, int]:
        """Return public report columns."""
        out = asdict(self)
        del out["previous"]
        return out


@dataclass(slots=True)
class Paired:
    """Matched outcomes with a separate tally for the first cut on each page."""

    n: int = 0
    pages: int = 0
    changed: int = 0
    before: int = 0
    after: int = 0
    gains: int = 0
    losses: int = 0
    page_up: int = 0
    page_down: int = 0
    first_up: int = 0
    first_down: int = 0
    letter_up: int = 0
    letter_down: int = 0
    new_up: int = 0
    new_down: int = 0
    n6: int = 0
    prior6: int = 0
    result6: int = 0
    up6: int = 0
    down6: int = 0
    previous: int = -1
    net: int = 0

    def add(self, t: Case, old: Words, trial: Words) -> None:
        """Track wins and losses in article order for the same requests."""
        if MISSING in {old, trial}:
            raise ValueError("A matched comparison needs two completed ballots")
        self.n += 1
        good = old[0] == t.words[0]
        better = trial[0] == t.words[0]
        self.before += good
        self.after += better
        self.changed += old[0] != trial[0]
        up, down = better and not good, good and not better
        if self.previous != t.page:
            self.pages += 1
            self.page_up += self.net > 0
            self.page_down += self.net < 0
            self.net = 0
            self.first_up += up
            self.first_down += down
            self.previous = t.page
        self.gains += up
        self.losses += down
        self.net += int(up) - int(down)
        self.letter_up += up and t.letters
        self.letter_down += down and t.letters
        self.new_up += up and t.new
        self.new_down += down and t.new
        if t.words[-1]:
            self.n6 += 1
            self.prior6 += old == t.words
            self.result6 += trial == t.words
            if old != trial:
                self.up6 += trial == t.words
                self.down6 += old == t.words

    def columns(self) -> dict[str, int]:
        """Close the final article without mutating intermediate counts."""
        if (
            self.after - self.before != self.gains - self.losses
            or self.result6 - self.prior6 != self.up6 - self.down6
        ):
            raise ValueError("Inconsistent paired gains")
        out = asdict(self)
        out["page_up"] += self.net > 0
        out["page_down"] += self.net < 0
        del out["previous"], out["net"]
        return out
