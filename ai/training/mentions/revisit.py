"""Check a second act of writing after an inferred Collection is complete."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.mentions.edges import labelled, omitted, rows, table
from ai.training.mentions.prepare import OUT, PROSE, WIDTH
from ai.training.mentions.writing import (
    CAST,
    HORIZON,
    SITE,
    Writer,
    agreement,
    remaining,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.mentions.writing import Tokens

# The last two choices compare the shorter and the longer origin at equal size.
OPTIONS = ("Direct", "Lead", "Words", "Phrase", "Last", "Short", "Long")
RECORD = 3 + 4 * SITE


class Trial(NamedTuple):
    """The proposed Y and the hidden number of words matching each response."""

    point: int
    n: int
    m: int
    changed: bool
    size: int
    real: int
    hits: Tokens


def trials(obs: Writer, transfers: memoryview[int]) -> Iterator[Trial]:
    """Restore new and old witnesses for each choice through the right edge."""
    for off in range(0, len(transfers), RECORD):
        p, n, m = transfers[off : off + 3]
        group, width, fragment = obs.requests[p * 4 : p * 4 + 3]
        a = CAST * p
        size = obs.cast[a + 3]
        start = obs.pools[group * 3]
        original = [obs.next_at(start + obs.cast[a + j]) for j in (0, 5, 6)]
        prefix = original[1][:size]
        if prefix != original[2][:size] or not 0 < size < HORIZON:
            raise ValueError("Ill-formed proposal")
        future = tuple(obs.text[p + 1 : p + 1 + HORIZON])
        hits = [agreement(candidate, future) for candidate in original]
        forbidden = {
            obs.sites[SITE * (start + j)] for j in range(obs.pools[3 * group + 1])
        }
        for j in range(off + 3, off + RECORD, SITE):
            if transfers[j] in forbidden:
                raise ValueError("Re-used a training article")
            after = tuple(transfers[j + 3 : j + 3 + HORIZON])
            hits.append(agreement((*prefix, *after), future) if transfers[j] else 0)
        yield Trial(p, n, m, fragment < width, size, remaining(future), tuple(hits))


@dataclass
class Comparison:
    """Paired counts for the word following the proposed extension."""

    one: int = 0
    three: int = 0
    win: int = 0
    loss: int = 0
    pages: Counter[int] = field(default_factory=Counter)

    def add(self, page: int, t: Trial, index: int) -> None:
        """Compare to Phrase within the first five rules, and to Short for Long."""
        k = t.size
        reached = t.hits[index]
        other = t.hits[5 if index >= 5 else 3]
        self.one += reached > k
        self.three += reached >= k + 3 and t.real >= k + 3
        d = int(reached > k) - int(other > k)
        if d:
            self.pages[page] += d
            self.win += d > 0
            self.loss += d < 0


@dataclass
class Summary:
    """Unconditional successes include writing every word of Y correctly."""

    n: int = 0
    enough: int = 0
    correct: int = 0
    pages: set[int] = field(default_factory=set)
    counts: list[Comparison] = field(
        default_factory=lambda: [Comparison() for _ in OPTIONS]
    )

    def add(self, page: int, trial: Trial) -> None:
        """Retain errors in the proposed extension."""
        self.n += 1
        self.enough += trial.real >= trial.size + 3
        self.correct += trial.hits[1] >= trial.size
        self.pages.add(page)
        for i, c in enumerate(self.counts):
            c.add(page, trial, i)

    def show(self, name: str) -> None:
        """Report first- and second-stage denominators separately."""
        print(name, self.n, len(self.pages), self.enough, self.correct)
        for method, c in zip(OPTIONS, self.counts, strict=True):
            print(
                method,
                c.one,
                c.three,
                c.win,
                c.loss,
                sum(d > 0 for d in c.pages.values()),
                sum(d < 0 for d in c.pages.values()),
            )


def unseen(t: Trial, obs: Writer) -> bool:
    """Certify absence of the literal visible suffix plus k+1 actual words."""
    if t.real <= t.size:
        return False
    available = obs.requests[4 * t.point + 1] + t.size + 1
    width = min(available, WIDTH + 1)
    if obs.count(t.point + t.size + 1, width):
        return False
    if max(t.hits[0], t.hits[1], t.hits[2], t.hits[6]) > t.size:
        raise ValueError("Literal continuation cannot be novel")
    return True


@dataclass
class Variety:
    """Count how much successful new writing is repetition."""

    joins: set[Tokens] = field(default_factory=set)
    phrases: set[Tokens] = field(default_factory=set)
    following: Counter[int] = field(default_factory=Counter)

    def record(self, obs: Writer, t: Trial) -> None:
        """Count distinct folded Masses around a successful join."""
        if t.hits[3] <= t.size:
            return
        a = t.point * 4
        width, x = obs.requests[a + 1 : a + 3]
        end = t.point + 1 + t.size
        self.joins.add(tuple(obs.text[t.point + 1 - width : end + 1]))
        self.phrases.add(tuple(obs.text[t.point + 1 - x : end]))
        self.following[obs.text[end]] += 1


def score(split: str) -> None:
    """Check fresh page votes and the matching number of votes on the last word."""
    counts: dict[str, Summary] = defaultdict(Summary)
    variety = Variety()
    flags = omitted(split)
    obs = Writer(OUT / split)
    start = {
        q.key + q.start: q.stop - q.start - 1
        for q in labelled(split, flags)
        if q.source[q.start].isalpha()
    }
    pages = (PROSE / f"{split}.ids").read_text(encoding="utf-8").splitlines()
    sequence = iter(rows(split))
    base, row, text = next(sequence)
    for t in trials(obs, table(OUT / split / "transfer")):
        while t.point >= base + len(text):
            base, row, text = next(sequence)
        page = int(pages[row])
        counts["all"].add(page, t)
        if t.n >= 2:
            counts["another"].add(page, t)
            if row not in flags and not obs.count(t.point, WIDTH + 1):
                counts["fresh_prefix"].add(page, t)
            if t.changed:
                counts["changed"].add(page, t)
                if unseen(t, obs):
                    counts["unseen"].add(page, t)
                    variety.record(obs, t)
                    if text[t.point - base + t.size + 1].isalpha():
                        counts["unseen_word"].add(page, t)
                    if t.point in start:
                        counts["unseen_first"].add(page, t)
            if t.point in start:
                counts["first"].add(page, t)
                if (
                    t.size == start[t.point]
                    and t.hits[1] >= t.size
                    and obs.requests[4 * t.point + 2] == 1
                ):
                    counts["correct_link"].add(page, t)
        if t.changed and t.m >= 2:
            counts["both"].add(page, t)
    print(
        "unseen Phrase successes / distinct joins / XY / next tokens / largest next count"
    )
    print(
        variety.following.total(),
        len(variety.joins),
        len(variety.phrases),
        len(variety.following),
        max(variety.following.values(), default=0),
    )
    print("group proposals pages n3 correct_extension")
    print("method 1 3 gains losses pages_up pages_down")
    for name, group in counts.items():
        group.show(name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    score(parser.parse_args().split)
