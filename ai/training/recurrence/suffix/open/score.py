"""Score returns on every prefix, retaining original, repeated and unseen openings."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.ledger import DATA, clean, numbers, records
from ai.training.recurrence.openings import Vocab
from ai.training.recurrence.suffix.open.write import OUTPUT
from ai.training.recurrence.suffix.returns.score import Marked, apply
from ai.training.recurrence.suffix.returns.write import OUTPUT as REFERENCE
from ai.training.recurrence.suffix.write import INDEX, OUT, SOURCE

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Record, Seq


class Return(NamedTuple):
    """One actual switch, with the vote and the evidence for distinct donors."""

    marker: Marked
    pages: bool
    names: bool
    tied: bool
    original: Seq


def parse(text: str) -> Return | None:
    """Recover the original vote, spelling and two extra support checks."""
    if text == "-":
        return None
    x = numbers(text)
    w, n, tie, _, _, step, pages, names = x[:8]
    if not 1 <= w <= 5 or n < 2 or not 0 <= step < 6:
        raise ValueError("Invalid switch")
    return Return(
        Marked(x[8:], w, step), bool(pages), bool(names), bool(tie), x[:6] + x[8:]
    )


def checked(t: Return | None, original: str) -> None:
    """Check both the switch and the complete winning proposal on shared cuts."""
    if apply(original) != (t.marker if t else None) or (
        t and t.original != numbers(original)
    ):
        raise ValueError("Changed choice in an original opening")


class Original(NamedTuple):
    """The separate five-position screen is evaluated only after writing."""

    key: tuple[int, int]
    previous: Marked | None
    returned: Record


def previous(split: str) -> Iterator[Original]:
    """Reconstruct the original two-anchor choice on previously eligible prompts."""
    for d, m in zip(
        records(REFERENCE / f"{split}.tsv"), records(DATA / f"{split}.tsv"), strict=True
    ):
        key = int(d["row"]), int(d["cut"])
        if key != (int(m["row"]), int(m["cut"])):
            raise ValueError("Different original cuts")
        votes, _, _, step = numbers(m["move_vote"])
        choice = None
        if votes >= 2 and step < 6:
            choice = Marked(numbers(m["move"]), int(m["w"]), step)
        yield Original(key, choice, d)


class Opening(NamedTuple):
    """A visible prefix, its hidden future and the three writing decisions."""

    row: int
    visible: Seq
    truth: Seq
    whole: Seq
    old: Original | None
    eligible: bool
    one: Return | None
    own: Return | None
    clear: bool

    def choices(self) -> dict[str, Marked]:
        """Make the spelling and distinctness comparisons on the same votes."""
        out: dict[str, Marked] = {}
        if self.one:
            out["one"] = self.one.marker
        if self.own:
            m = self.own.marker
            out["own"] = m
            out["shift"] = m.shift(self.visible)
            out["combined"] = m
            if self.own.names and self.own.pages:
                out["distinct"] = m
            if not self.own.tied:
                out["untied"] = m
        if self.old and self.old.previous:
            out["prefer"] = self.old.previous
            out["combined"] = self.old.previous
        return out


def proposals(split: str) -> Iterator[tuple[tuple[int, int], Record]]:
    """Read all prefixes with a legal start, in lead and then cut order."""
    for d in records(OUTPUT / f"{split}.tsv"):
        yield (int(d["row"]), int(d["cut"])), d


def candidates(split: str, words: Vocab) -> Iterator[Opening]:
    """Join literal and expanded replies, counting unsupported cuts as misses."""
    tagged = previous(split)
    last = next(tagged, None)
    choices = proposals(split)
    claim = next(choices, None)
    literal = records(OUT / f"{split}.all.tsv")
    clear = clean(split)
    with (SOURCE / f"{split}.txt").open(encoding="utf-8") as f:
        for r, line in enumerate(f):
            row = (*words.encode(line), 0)
            for q in range(1, len(row)):
                d = next(literal)
                if (int(d["row"]), int(d["cut"])) != (r, q):
                    raise ValueError("Inconsistent opening")
                present = claim[1] if claim and claim[0] == (r, q) else None
                one = parse(present["one"]) if present else None
                own = parse(present["own"]) if present else None
                old = last if last and last.key == (r, q) else None
                if old:
                    checked(one, old.returned["one"])
                    checked(own, old.returned["own"])
                    last = next(tagged, None)
                if present:
                    claim = next(choices, None)
                yield Opening(
                    r,
                    row[:q],
                    row[q : q + 6],
                    numbers(d["whole"]),
                    old,
                    bool(present),
                    one,
                    own,
                    r in clear,
                )
    if claim or last or next(literal, None):
        raise ValueError("Extra proposals")


@dataclass
class Effect:
    """Matched changes to the literal answer, including cases where both miss."""

    chosen: int = 0
    first: int = 0
    full: int = 0
    eligible: int = 0
    changed: int = 0
    wins: int = 0
    losses: int = 0
    pages: Counter[int] = field(default_factory=Counter)

    def add(self, t: Opening, m: Marked) -> None:
        """Give no change in credit to an unchanged reply."""
        self.chosen += 1
        new = m.proposal
        y = t.truth
        self.first += int(new[:1] == y[:1]) - int(t.whole[:1] == y[:1])
        gain = int(new == y) - int(t.whole == y)
        self.full += gain
        if 0 not in y:
            self.eligible += 1
            self.changed += new != t.whole
            self.wins += gain > 0
            self.losses += gain < 0
            if gain:
                self.pages[t.row] += gain

    def values(self) -> tuple[int, ...]:
        """Compare the number of pages with net gains and net losses."""
        return (
            self.chosen,
            self.eligible,
            self.changed,
            self.wins,
            self.losses,
            self.wins - self.losses,
            sum(n > 0 for n in self.pages.values()),
            sum(n < 0 for n in self.pages.values()),
        )


@dataclass
class Panel:
    """Counts for all cuts and a separate denominator with six future tokens."""

    n: int = 0
    eligible: int = 0
    real: int = 0
    whole: int = 0
    first: int = 0
    full: int = 0
    effects: dict[str, Effect] = field(default_factory=lambda: defaultdict(Effect))

    def add(self, t: Opening, choices: dict[str, Marked]) -> None:
        """Record denominators before filtering by intervention."""
        self.n += 1
        self.eligible += t.eligible
        enough = 0 not in t.truth
        self.real += enough
        self.whole += enough and t.whole == t.truth
        self.first += t.whole[:1] == t.truth[:1]
        self.full += t.whole == t.truth
        for name, m in choices.items():
            self.effects[name].add(t, m)

    def results(self) -> None:
        """Add the observed gains and losses to the common fallback."""
        print(
            "cuts",
            self.n,
            self.eligible,
            self.real,
            "whole",
            self.first,
            self.full,
            self.whole,
        )
        for name, a in self.effects.items():
            print(
                name,
                self.first + a.first,
                self.full + a.full,
                self.whole + a.wins - a.losses,
                *a.values(),
            )


def band(t: Opening, v: Vocab) -> str:
    """Classify the first visible word using only training exposure."""
    x = t.visible[0]
    if x >= v.first_new:
        return "unseen"
    n = v.counts[x + 1] - v.counts[x]
    if n < 10:
        return "1-9"
    if n < 1000:
        return "10-999"
    if n < 100000:
        return "1000-99999"
    return "100000+"


@dataclass
class Unique:
    """Take the first switched prefix in each group before checking its target."""

    seen: set[tuple[str, Seq]] = field(default_factory=set)
    counts: dict[str, Effect] = field(default_factory=lambda: defaultdict(Effect))

    def add(self, t: Opening, v: Vocab) -> None:
        """Separate repeated prompts, copied forms and repeated estimates of a site."""
        if not t.own:
            return
        m = t.own.marker
        w = m.width
        keys = {
            "prompt": t.visible,
            "page": (t.row,),
            "return": (t.row, len(t.visible) + m.step, w),
            "spelling": t.visible[:w],
        }
        for name, key in keys.items():
            if (name, key) not in self.seen:
                self.seen.add((name, key))
                self.counts[name].add(t, m)
        self.counts[band(t, v)].add(t, m)
        self.counts["one_mass" if w == 1 else "several"].add(t, m)
        self.counts["complete" if m.step + w <= 6 else "part"].add(t, m)


def run(split: str) -> None:
    """Count unrestricted and previously unavailable gains and losses."""
    v = Vocab(INDEX)
    panels: dict[str, Panel] = defaultdict(Panel)
    unique: dict[str, Unique] = defaultdict(Unique)
    for t in candidates(split, v):
        choices = t.choices()
        side = "screen" if t.old else "outside"
        for name in ("all", side):
            panels[name].add(t, choices)
            if t.clear:
                panels[name + "_clear"].add(t, choices)
            unique[name].add(t, v)
    print("cuts all eligible real whole first full six")
    print(
        "rule first full six selected selected6 changed6 gained lost net pages+ pages-"
    )
    for name, p in panels.items():
        print(name)
        p.results()
    print("sample group selected selected6 changed6 gained lost net pages+ pages-")
    for sample, u in unique.items():
        for name, c in u.counts.items():
            print(sample, name, *c.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
