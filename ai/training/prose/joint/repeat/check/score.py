"""Recount pilot effects after a complete opening ledger is on disk."""

from __future__ import annotations

import csv
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.gap.check.replay import PILOT
from ai.training.prose.joint.gap.check.sample import table
from ai.training.prose.joint.recur.check.reader import ABSENT, Archive, confirmed
from ai.training.prose.joint.recur.check.score import clear

from .replay import LEDGER, NAMES, ROOT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.joint.gap.check.replay import Words

DATA = ROOT / "pilot"
type Summary = dict[tuple[str, ...], Words]


class Trial(NamedTuple):
    """A recorded opening, its page, prior writing and actual remaining positions."""

    line: Words
    page: int
    original: Words
    future: Words
    clear: bool

    @property
    def left(self) -> int:
        """The available author length, negative if the writer passed End."""
        return len(self.future) - self.line[1]

    @property
    def correct(self) -> bool:
        """Exact agreement through the first mark, or through zero words."""
        n = self.line[1]
        return self.original[:n] == self.future[:n]

    def answer(self, n: int) -> Words:
        """Supply the author positions after the newly written prefix."""
        if self.left < 0:
            raise ValueError("No observable position")
        shift = self.line[1]
        return (*self.future[shift : shift + n], *((0,) * max(0, n - self.left)))


def trials(source: Archive) -> Iterator[Trial]:
    """Locate the author continuation only after reading a saved ledger record."""
    directory = PILOT / "prose" / "dev"
    starts, pages, text = (table(directory / k) for k in ("starts", "pages", "text"))
    bounds = [p - i - 2 for i, p in enumerate(starts)]
    screens: dict[int, bool] = {}
    for line in LEDGER.iter_unpack((DATA / "ledger").read_bytes()):
        i, n = line[:2]
        row = bisect_right(bounds, i) - 1
        cut = i - bounds[row] + 1
        words = tuple(text[starts[row] : starts[row + 1] - 1])
        original = ()
        if n:
            source.cache.clear()
            move = source.ask(words[:cut]).whole
            if move is None or not confirmed(move):
                raise ValueError("Expected confirmed origin")
            original = move.response(source)
            if original[n - 1] != line[3] or len(original) != 6:
                raise ValueError("Unexpected shifted prefix")
        if line[23] and row not in screens:
            source.cache.clear()
            screens[row] = clear(source, words)
        yield Trial(line, pages[row], original, words[cut:], screens.get(row, False))


@dataclass
class Panel:
    """Keep page totals independently of whether the openings are contiguous."""

    n: int = 0
    before: int = 0
    after: int = 0
    changed: int = 0
    wins: int = 0
    losses: int = 0
    delta: Counter[int] = field(default_factory=Counter)

    def add(self, trial: Trial, a: Words, b: Words) -> None:
        """Compare a baseline and repeated-origin reply up to a common width."""
        if not a or len(a) != len(b):
            raise ValueError("Inconsistent horizon")
        target = trial.answer(len(b))
        before, after = a == target, b == target
        self.n += 1
        self.before += before
        self.after += after
        self.changed += a != b
        self.wins += after and not before
        self.losses += before and not after
        self.delta[trial.page] += int(after) - int(before)

    def fields(self) -> Words:
        """Compare article signs and the extreme signed shifts."""
        return (
            self.n,
            len(self.delta),
            self.changed,
            self.before,
            self.after,
            self.wins,
            self.losses,
            sum(n > 0 for n in self.delta.values()),
            sum(n < 0 for n in self.delta.values()),
            max(0, *self.delta.values()),
            min(0, *self.delta.values()),
        )


def comparisons(
    case: Trial, alphabetic: set[int], seen: set[int]
) -> Iterator[tuple[str, str]]:
    """Enumerate applicable controls at an observable position."""
    yield "all", "one"
    yield "all", "last_free"
    if not case.line[23]:
        return
    scopes = ["linked"]
    if case.page not in seen:
        seen.add(case.page)
        scopes.append("first_linked")
    if case.clear:
        scopes.append("clear")
    if case.line[3] in alphabetic:
        scopes.append("letter")
    if case.answer(1)[0] in alphabetic:
        scopes.append("author_letter")
    if case.line[4] == 0:
        scopes.append("unknown")
    if case.line[1]:
        scopes.append("correct_prompt" if case.correct else "changed_prompt")
    if case.line[24] >= 3:
        scopes.append("more_than_two")
    if case.line[25] and case.line[26]:
        scopes.append("different_y_pages")
    for scope in scopes:
        for ref in ("one", "last_free", "any"):
            yield scope, ref
    if case.line[43]:
        yield "extra_witnesses", "any"
        yield "extra_witnesses", "different"


def replies(source: Archive, row: Words, *, column: bool) -> dict[str, Words]:
    """Read physical donor replies for the relevant vote convention."""
    slot = 2 if column else 3
    addresses = {
        "one": row[9 if column else 7],
        "last_free": row[12 + slot],
        "bound": row[27 + slot],
        "any": row[35 + slot],
        "different": row[43 + slot],
    }
    addresses["last_free"] = addresses["last_free"] or addresses["one"]
    return {key: source.reply(p) if p else ABSENT for key, p in addresses.items()}


def verify(name: str, wanted: Summary) -> None:
    """Require complete coverage, with no duplicate keys or inconsistent cells."""
    n = len(wanted)
    cells = len(next(iter(wanted.values())))
    with (DATA / name).open(encoding="utf-8") as f:
        items = csv.reader(f, delimiter="\t")
        next(items)
        for row in items:
            key = tuple(row[:-cells])
            if wanted.pop(key) != tuple(map(int, row[-cells:])):
                raise ValueError((name, key))
    if wanted:
        raise ValueError(f"Missing rows in {name}")
    print(name, n)


def letters() -> set[int]:
    """Identify wholly alphabetic Masses directly from the two vocabularies."""
    known = PILOT / "links" / "index" / "words"
    extra = PILOT / "prose" / "dev" / "new"
    symbols = known.read_text(encoding="utf-8") + extra.read_text(encoding="utf-8")
    return {i for i, s in enumerate(symbols.rstrip("\n").split("\n")) if s.isalpha()}


def score() -> None:
    """Recreate all numeric cells before opening the writer's scoring tables."""
    alphabetic = letters()
    source = Archive(PILOT)
    scopes = {label: Counter[str]() for label in NAMES}
    pages = {label: set[int]() for label in NAMES}
    totals: dict[tuple[str, ...], Panel] = defaultdict(Panel)
    for trial in trials(source):
        row = trial.line
        for bit, label in enumerate(NAMES):
            if not row[2] & (1 << bit):
                continue
            scope = scopes[label]
            scope["n"] += 1
            scope["assigned"] += bool(row[23])
            scope["available"] += trial.left >= 0
            scope["sixes"] += trial.left >= 6
            scope["correct"] += trial.correct
            if trial.left < 0:
                continue
            columns = replies(source, row, column=True)
            whole = replies(source, row, column=False)
            for group, base in comparisons(trial, alphabetic, pages[label]):
                for horizon, width, answers in (
                    ("one", 1, columns),
                    ("six", 6, whole),
                    ("through_end", 6, whole),
                ):
                    if horizon == "six" and trial.left < 6:
                        continue
                    before = answers[base][:width]
                    after = answers["bound"][:width] if row[23] else before
                    totals[(label, group, base, horizon)].add(trial, before, after)
            unused = 6 - row[1]
            if row[23] and 0 < unused < 6:
                for group in (
                    "linked",
                    "correct_prompt" if trial.correct else "changed_prompt",
                ):
                    totals[(label, group, "retained", "remaining")].add(
                        trial, trial.original[-unused:], whole["bound"][:unused]
                    )
    keys = ("n", "assigned", "available", "sixes", "correct")
    verify("scope", {(key,): tuple(c[k] for k in keys) for key, c in scopes.items()})
    verify("report", {key: panel.fields() for key, panel in totals.items()})


if __name__ == "__main__":
    score()
