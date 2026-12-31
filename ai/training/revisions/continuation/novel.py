"""Separate new questions from new answers and test concentration by interval."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from dataclasses import astuple, dataclass, fields
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.continuation.tables import MISSING, Written, numbers

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.revisions.continuation.tables import Words

LETTER = Struct("<7I")
SCREEN = Struct("<5I")
DRAFT = Struct("<614I")
PROMPTS = ("fifth", "first_difference", "first_offer", "first_switch")
type Interval = tuple[Words, Words]


def letters(folder: Path) -> set[tuple[int, int, int]]:
    """Collect absent pure-letter strings by cut, width and writer."""
    return {
        (n, k, side)
        for n, k, side, _, _, _, exposed in LETTER.iter_unpack(
            mapped(folder / "written" / "letter_checks")
        )
        if not exposed
    }


@dataclass
class Spelling:
    """Count exact replies and one-way and joint exposure."""

    requests: int = 0
    targets: int = 0
    replies: int = 0
    exact: int = 0
    baseline: int = 0
    wins: int = 0
    losses: int = 0
    new_target: int = 0
    new_reply: int = 0
    new_exact: int = 0
    new_base: int = 0

    def add(self, z: Event) -> None:
        """Require matching screenings if IDs agree across sides."""
        actual, issued, match, base, a, b = z[:6]
        if (a and not actual) or (b and not issued):
            raise ValueError("Missing words")
        if match and a != b:
            raise ValueError("Impossible exposure")
        self.requests += 1
        self.targets += actual
        self.replies += issued
        self.exact += match
        self.baseline += base
        self.wins += match and not base
        self.losses += base and not match
        self.new_target += a
        self.new_reply += b
        self.new_exact += match and a
        self.new_base += base and a


@dataclass
class Novel(Spelling):
    """Six-position exposures before removing nonletters."""

    pages: int = 0
    token_target: int = 0
    token_reply: int = 0
    token_exact: int = 0
    token_base: int = 0
    new_pages: int = 0
    previous: int = -1
    previous_new: int = -1

    def count(self, row: int, outcome: Event) -> None:
        """Collect the paired observations once per eligible decision."""
        z = outcome
        self.add(z)
        if z.match and z.ta != z.tb:
            raise ValueError("Inconsistent token exposure")
        self.pages += row != self.previous
        self.previous = row
        self.token_target += z.ta
        self.token_reply += z.tb
        self.token_exact += z.ta and z.match
        self.token_base += z.ta and z.base
        if z.a and z.match:
            self.new_pages += int(self.previous_new != row)
            self.previous_new = row


class Event(NamedTuple):
    """Both the author and the issued words have separate opportunities."""

    actual: bool
    issued: bool
    match: bool
    base: bool
    a: bool
    b: bool
    ta: bool = False
    tb: bool = False


def template(ledger: Written, n: int) -> Interval:
    """Predict a replacement using only the winning return and the visible input."""
    source = ledger.record(n)
    if source.before >= 6:
        raise ValueError("No old positions proposed")
    row, cut = ledger.locate(n)
    old = ledger.old.row(row)
    opening = ledger.current.row(row)[:cut]
    issued = ledger.answer(n, "marked")
    x = old[source.anchor : source.anchor + source.resume]
    y = opening[cut - source.gap :] + issued[: source.before]
    return x, y


def save(path: Path, summary: dict[str, Spelling] | dict[str, Novel]) -> None:
    """Write counter names and their values."""
    with path.open("w", encoding="ascii", newline="") as stream:
        table = csv.writer(stream, delimiter="\t", lineterminator="\n")
        names = fields(next(iter(summary.values())))
        end = next((i for i, f in enumerate(names) if f.name == "previous"), len(names))
        table.writerow(["group", *(f.name for f in names[:end])])
        for label, v in sorted(summary.items()):
            table.writerow([label, *astuple(v)[:end]])


class Six:
    """Collect the observations needed to distinguish repeated intervals."""

    def __init__(
        self, folder: Path, ledger: Written, fresh: set[tuple[int, int, int]]
    ) -> None:
        """Order intervals by issued frequency before scoring."""
        self.ledger, self.fresh = ledger, fresh
        out = folder / "written"
        self.stream = mapped(out / "issued6")
        self.seen = numbers(out / "widths")
        self.alpha = (out / "alphabetic").read_bytes()
        self.dates = (out / "dates").read_bytes()
        self.candidates = {
            n: template(ledger, n)
            for n, _, _, _, shared in SCREEN.iter_unpack(self.stream)
            if shared != MISSING
        }
        # Ties are broken by first appearance. Counts use proposals only.
        self.totals = Counter(self.candidates.values())
        self.ranks = {key: i for i, (key, _) in enumerate(self.totals.most_common(), 1)}
        self.first: set[Interval] = set()
        self.distinct: set[tuple[int, int]] = set()
        self.previous = -1

    def groups(self, n: int, shared: int) -> list[str]:
        """Label decisions using only proposed intervals, dates and training."""
        info = self.ledger.record(n)
        row, cut = self.ledger.locate(n)
        groups = ["offered", ("early", "transition", "later")[self.dates[row]]]
        if self.previous != row:
            groups.append("first_offer")
            self.previous = row
        if shared != MISSING:
            key = self.candidates[n]
            x, y = key
            groups += [
                "old_positions",
                "seen_interval" if shared else "unseen_interval",
                "skip" if x else "insert",
                "now" if not info.before else "after_extra",
                "alpha" if all(self.alpha[w] for w in x + y) else "other",
                "gap_" + str(info.gap),
            ]
            if x and all(self.alpha[w] for w in x + y):
                groups.append("alpha_both")
                if not shared:
                    groups.append("alpha_both_unseen")
            if info.before and not shared:
                groups.append("after_extra_unseen")
            if (row, cut + info.before) not in self.distinct:
                self.distinct.add((row, cut + info.before))
                groups.append("first_return")
            if key not in self.first:
                self.first.add(key)
                groups.append("first_interval")
                if not shared:
                    groups.append("first_unseen_interval")
            if self.totals[key] == 1:
                groups.append("singleton")
            for limit in (10, 100):
                groups.append(
                    ("top" if self.ranks[key] <= limit else "without") + str(limit)
                )
        else:
            groups.append("literal_only")

        return groups

    def event(self, screen: tuple[int, ...]) -> Event:
        """Compare a single prediction after fixing templates."""
        n = screen[0]
        row, cut = self.ledger.locate(n)
        truth = self.ledger.current.row(row)[cut : cut + 6]
        reply = self.ledger.answer(n, "marked")
        actual = len(truth) == 6
        issued = bool(reply[-1] and reply[0] != MISSING)
        finish = (n + 6) * 4
        ta = (
            actual
            and max(self.seen[finish : finish + 3]) < 6
            and self.ledger.record(n + 6).old_width < 6
        )
        tb = not any(screen[1:4])
        a, b = (n, 6, 0) in self.fresh, (n, 6, 1) in self.fresh
        if (a and not ta) or (b and not tb):
            raise ValueError("Pure letter absence requires token absence")
        return Event(
            actual,
            issued,
            truth == reply,
            truth == self.ledger.answer(n, "base"),
            a,
            b,
            ta,
            tb,
        )

    def save(self, folder: Path) -> None:
        """Measure dependence on repeated templates and earlier appearances."""
        results: dict[str, Novel] = defaultdict(Novel)
        for screen in SCREEN.iter_unpack(self.stream):
            event = self.event(screen)
            row, _ = self.ledger.locate(screen[0])
            for group in self.groups(screen[0], screen[4]):
                results[group].count(row, event)
        save(folder / "results" / "novel.tsv", results)


def draft_text(packet: tuple[int, ...], method: int) -> Words:
    """Recover emitted words, excluding the stop code."""
    start = 3 + 38 * method
    return packet[start + 2 : start + 2 + packet[start + 1]]


def long(folder: Path, ledger: Written, fresh: set[tuple[int, int, int]]) -> None:
    """Check self-written continuations after removal of all nonletters."""
    out = folder / "written"
    samples: dict[str, Spelling] = defaultdict(Spelling)
    for packet in DRAFT.iter_unpack(mapped(out / "drafts")):
        n, flags = packet[:2]
        row, cut = ledger.locate(n)
        truth = ledger.current.row(row)[cut:]
        base = draft_text(packet, 1)
        chosen = draft_text(packet, 3)
        for k in (12, 36):
            actual, issued = len(truth) >= k, len(chosen) >= k
            exact = actual and truth[:k] == chosen[:k]
            control = actual and truth[:k] == base[:k]
            unseen = (n, k, 0) in fresh, (n, k, 1) in fresh
            for i, key in enumerate(PROMPTS):
                if flags & (1 << i):
                    samples[f"{key}_{k}"].add(
                        Event(actual, issued, exact, control, *unseen)
                    )
    save(folder / "results" / "spelling.tsv", samples)


def report(folder: Path) -> None:
    """Write both independent checks under this split."""
    ledger, fresh = Written(folder), letters(folder)
    Six(folder, ledger, fresh).save(folder)
    long(folder, ledger, fresh)
