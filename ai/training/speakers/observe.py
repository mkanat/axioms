"""Align the speaker Masses of consecutive utterances in one debate."""

from __future__ import annotations

from collections import Counter, deque
from sys import intern
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import ROOT
from ai.training.corpus.speech.prepare import turns

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.corpus.speech.prepare import Turn

type Words = tuple[str, ...]
type Lags = Counter[tuple[int, bool]]

OUT = ROOT / "speakers"
RETURN = "ABACA"
ENTER = "ABCBD"
SIDES = (RETURN, ENTER)
END = "<End>"
OPENING = 6
CUTS = (3, 5, 12, 24)
STEPS = 6
KEEP = max(CUTS) + STEPS


class Row(NamedTuple):
    """A turn, with identity positions and a bounded record of its text."""

    row: int
    debate: str
    person: str
    pattern: str
    words: Words
    last: str

    @property
    def date(self) -> str:
        """Read the day of the meeting from its group ID."""
        return self.debate[:10]

    @property
    def chamber(self) -> str:
        """Recover the chamber for analysis."""
        return self.debate[11:].partition(".")[0]


def letters(history: Iterable[str]) -> str:
    """Replace each distinct speaker by a letter in first-appearance order."""
    keys: dict[str, str] = {}
    return "".join(keys.setdefault(p, chr(65 + len(keys))) for p in history)


def windows(source: Iterable[Turn], lags: Lags | None = None) -> Iterator[Row]:
    """Yield only windows of five consecutive, identified turns.

    Gaps include section boundaries and intervening editorial notes. Test
    position zero is the current speaker, with four speakers strictly earlier.
    """
    previous: deque[str] = deque(maxlen=12)
    debate = ""
    for turn in source:
        if turn.gap or turn.debate != debate or turn.speaker == "-":
            previous.clear()
        debate = turn.debate
        if turn.speaker == "-":
            continue
        person = intern(turn.speaker)
        if lags is not None:
            for d, older in enumerate(reversed(previous), 1):
                lags[(d, older == person)] += 1
        previous.append(person)
        if len(previous) < 5:
            continue
        text = tuple(intern(w.casefold()) for w in turn.words[:KEEP])
        yield Row(
            turn.row,
            intern(debate),
            person,
            intern(letters(list(previous)[-5:])),
            text if len(text) == KEEP else (*text, END),
            intern(turn.words[-1].casefold()) if turn.words else "",
        )


def survey(rows: list[Row], lags: Lags) -> None:
    """Report the common patterns, without any role metadata."""
    hits = [lags[(d, True)] for d in range(1, 13)]
    total = [n + lags[(d, False)] for d, n in enumerate(hits, 1)]
    print("Lag", *range(1, 13))
    print("Same", *hits)
    print("All", *total)
    counts = Counter(r.pattern for r in rows)
    marks = Counter((r.pattern, r.last) for r in rows)
    print("Five-turn windows", counts.total())
    print("Order  turns  ?  .")
    for pat, n in counts.most_common(12):
        print(pat, n, marks[(pat, "?")], marks[(pat, ".")])


def observe(part: str) -> list[Row]:
    """Make the two alignments used for writing, along with control patterns."""
    lags: Lags = Counter()
    rows = list(windows(turns(part), lags))
    print(part)
    survey(rows, lags)
    return rows


if __name__ == "__main__":
    observe("train")
