"""Check each spacing direction and every claimed outside article independently."""

from __future__ import annotations

from collections import Counter
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple, Protocol

from ai.training.prose.joint.gap.check.panels import Pilot
from ai.training.prose.joint.gap.check.replay import affordable

from .align import Archive, search, strict
from .replay import SPACING

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.joint.gap.check.replay import Decision, Site, Words

    from .align import Result

HEADER = Struct("<6I")
ANSWER = Struct("<19I")
SIZE = HEADER.size + 2 * ANSWER.size


class Chapters(Archive, Protocol):
    """The positional index with training article identities."""

    def page(self, address: int) -> int:
        """Give an opaque identity for the source article."""
        ...


class Interval(NamedTuple):
    """The two fixed neighbors, the inserted Mass and its origin."""

    p: int
    q: int
    a: int
    b: int
    x: int
    direction: int
    ambiguous: bool

    def patterns(self) -> tuple[Words, ...]:
        """Read AB, AXB, AX, XB and the two reversed intervals directly."""
        a, b, x = self.a, self.b, self.x
        return (a, b), (a, x, b), (a, x), (x, b), (b, a), (b, x, a)


def geometry(source: Archive, prompt: Words, site: Site, direction: int) -> Interval:
    """Try every interior deletion of the longer observed sequence."""
    p, k, q = site.p, site.length - 1, site.distance - 1
    given = prompt[-k - int(direction == 1) :]
    found = tuple(source.text[p + 1 - k - int(direction == 2) : p + 1])
    longer, shorter = (given, found) if direction == 1 else (found, given)
    choices = [j for j in range(1, k) if longer[:j] + longer[j + 1 :] == shorter]
    if not choices or choices[0] != k - q or not all(longer):
        raise ValueError("No canonical interior deletion")
    at = choices[0]
    return Interval(
        p, q, shorter[at - 1], shorter[at], longer[at], direction, len(choices) > 1
    )


def donor(source: Archive, prompt: Words, result: Result, p: int) -> Interval:
    """Use the first applicable direction when both describe one maximal site."""
    site = next(item for item in result.groups[3] if item.p == p)
    if site in result.groups[1]:
        return geometry(source, prompt, site, 1)
    if site in result.groups[2]:
        return geometry(source, prompt, site, 2)
    raise ValueError("Missing shift contributor")


def outside(source: Chapters, key: Words, home: int) -> set[int]:
    """Prove existence on up to two other articles or exhaust the occurrences."""
    seen = set()
    for p in source.hits(key):
        article = source.page(p)
        if article != home:
            seen.add(article)
            if len(seen) >= 2:
                break
    return seen


def check_sites(
    source: Chapters, key: Words, home: int, offered: tuple[int, int]
) -> set[int]:
    """Check counts and each supplied address without prescribing a witness order."""
    expected = outside(source, key, home)
    if not offered[0] and offered[1]:
        raise ValueError("Second witness without first")
    supplied = [p for p in offered if p]
    if len(supplied) != len(expected):
        raise ValueError("Wrong number of outside observations")
    articles = set()
    for p in supplied:
        if tuple(source.text[p + 1 - len(key) : p + 1]) != key:
            raise ValueError("Wrong supporting interval")
        articles.add(source.page(p))
    if home in articles or len(articles) != len(supplied):
        raise ValueError("Duplicate article or donor article")
    return expected


def different(u: set[int], v: set[int]) -> bool:
    """Require one witness for each pattern with distinct article identities."""
    return any(a != b for a in u for b in v)


def flags(seen: list[set[int]], *, ambiguous: bool) -> int:
    """Test the seven support properties from actual article sets."""
    ab, axb, ax, xb, ba, bxa = seen
    bits = (
        bool(ab),
        bool(axb),
        different(ab, axb),
        different(ax, xb),
        different(ba, bxa),
        len(ab) == len(axb) == 2,
        ambiguous,
    )
    return sum(int(value) << j for j, value in enumerate(bits))


def verify_answer(
    source: Chapters, interval: Interval, record: bytes, stats: Counter[str]
) -> int:
    """Verify one mode's origin, proof pairs, polarity and deletion ambiguity."""
    info = ANSWER.unpack(record)
    if info[:6] != interval[:6]:
        raise ValueError(f"Unexpected transfer coordinates for {interval}")
    home = source.page(interval.p)
    seen = []
    for index, key in enumerate(interval.patterns()):
        i = 7 + 2 * index
        articles = check_sites(source, key, home, (info[i], info[i + 1]))
        seen.append(articles)
        stats[f"proof_{len(articles)}"] += 1
    observed = flags(seen, ambiguous=interval.ambiguous)
    if observed != info[6]:
        raise ValueError(f"Wrong support flags for {interval}")
    stats["prompt" if interval.direction == 1 else "source"] += 1
    stats["ambiguous"] += interval.ambiguous
    stats["both"] += bool(observed & 4)
    return observed


def verify(
    source: Chapters, prompt: Words, one: Decision, result: Result, record: bytes
) -> tuple[Interval, Interval]:
    """Identify both elected contributors and require a matching strict gate."""
    vote = result.choices(source)[3]
    expected = (
        max(0, result.groups[0][0].length - 1) if result.groups[0] else 0,
        vote.length - 1,
        int(bool(strict(one, vote, whole=False))),
        int(bool(strict(one, vote, whole=True))),
    )
    if HEADER.unpack_from(record)[2:] != expected:
        raise ValueError("Wrong decision or prior width")
    return donor(source, prompt, result, vote.column), donor(
        source, prompt, result, vote.whole
    )


def check_record(
    source: Chapters,
    intervals: tuple[Interval, Interval],
    record: bytes,
    stats: Counter[str],
) -> None:
    """Require two complete proof sets at this opening."""
    for j, interval in enumerate(intervals):
        start = HEADER.size + j * ANSWER.size
        verify_answer(source, interval, record[start : start + ANSWER.size], stats)


def replay(path: Path = SPACING / "pilot" / "intervals") -> None:
    """Reconstruct every offer directly from the pilot's plain training text."""
    source = Pilot()
    stats: Counter[str] = Counter()
    with path.open("rb") as f:
        for t in source.openings():
            result = search(source, t.q, t.one.length, stats)
            if not result.groups[3]:
                continue
            record = f.read(SIZE)
            lower, _ = affordable(source, t.q, t.one.length)
            prior = max(
                (s.length - 1 for s in source.sites(t.q, lower) if s.distance >= 2),
                default=0,
            )
            if HEADER.unpack_from(record)[:2] != (t.i, prior):
                raise ValueError(f"Wrong ID or replacement length for cut {t.i}")
            intervals = verify(source, t.q, t.one, result, record)
            check_record(source, intervals, record, stats)
            stats["offers"] += 1
        if f.read(1):
            raise ValueError("Extra observations")
    for label, n in sorted(stats.items()):
        print(label, n)


if __name__ == "__main__":
    replay()
