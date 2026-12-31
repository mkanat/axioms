"""Put a three-word Collection before a four-digit ordinary Mass by witnessed positions."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading import number, roles, unshared
from ai.training.simple.reading.corpus import DATA, SPLITS, fold, path, rank, rows
from ai.training.simple.reading.record import save, tsv

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.simple.reading.corpus import Words
    from ai.training.simple.reading.roles import Context, Pair, Term

OUT = DATA / "collections"
OFFSETS = (-3, -2, -1)
PRINCIPAL = "move"
TABLES = (
    "A",
    "crossed",
    PRINCIPAL,
    "reverse",
    "order",
    "reveal",
    "fixed",
    "same_position",
)
EXTRA = ("one", "unlicensed", "no_prefix", "need_prefix")
METHODS = (*TABLES, *EXTRA)
HEADER = "row rule status origin support moved words"
type Pattern = tuple[int | str, ...]
type Witness = tuple[Pattern, Term]
type Index = dict[Term, set[Pattern]]


def window(text: Words, origin: int, *, target: bool) -> Context:
    """Keep ordinary neighbors or only the preceding Simple positions before the cut."""
    left, right = (-9, -4) if target else (-6, 6)
    return tuple(
        (j - origin, text[j])
        for j in range(max(0, origin + left), min(len(text), origin + right + 1))
        if j != origin and not number.number(text[j])
    )


class Target(NamedTuple):
    """Retain the visible word positions and a Collection learned from training only."""

    before: Context
    words: Words

    @classmethod
    def observe(cls, text: Words, p: int) -> Target:
        """Reject any Collection that would supply another four-digit origin."""
        prior = window(text, p, target=True)
        words = text[p - 3 : p] if p >= 3 else ()
        return cls(prior, () if any(map(number.number, words)) else words)


class Training(NamedTuple):
    """Keep both original neighbors fixed while changing their correspondences."""

    first_half: bool
    actual: int
    proposed: int | None
    sources: Pair
    targets: tuple[Target, Target]

    def vote(self, rule: str) -> int | None:
        """Use unlabeled B assignments only on pages admitted by the fixed criterion."""
        if self.first_half:
            return 1 - self.actual if rule == "crossed" else self.actual
        if rule in {"A", "crossed"} or self.proposed is None:
            return None
        if rule == "order":
            return 0
        if rule == "reverse":
            return 1 - self.proposed
        if rule == "reveal":
            return self.actual
        return self.proposed


def evidence() -> list[Training]:
    """Align on the same two unique origins as in the earlier study."""
    out = []
    with path("train", "same", "clean").open(encoding="ascii") as f:
        clean = {int(line) for line in f}
    for who, a, b in rows("train"):
        if who.row not in clean:
            continue
        source, simple = fold(a), fold(b)
        record = roles.example(who, source, simple)
        if record is None:
            continue
        p, q, i, j = record.origins
        first = int(rank("half", who.code()), 16) % 2 == 0
        out.append(
            Training(
                first,
                record.crossed,
                None if first else unshared.unordered(record),
                (window(source, i, target=False), window(source, j, target=False)),
                (Target.observe(simple, p), Target.observe(simple, q)),
            )
        )
    print(
        "Pages",
        len(out),
        "admitted B",
        sum(x.proposed is not None for x in out),
        flush=True,
    )
    return out


def plan(text: Words, origin: Context, rule: str) -> Pattern:
    """Keep observed placements as a unit, breaking repeated-word ties by proximity."""
    if rule == "fixed":
        return text
    pattern: list[int | str] = []
    for target, word in zip(OFFSETS, text, strict=True):
        allowed = [
            d
            for d, w in origin
            if word == w and (rule != "same_position" or d == target)
        ]
        if allowed:
            offset = min(allowed, key=lambda d, t=target: (abs(d - t), abs(d), d))
            pattern.append(offset)
        else:
            pattern.append(word)
    return tuple(pattern)


@dataclass(slots=True)
class Observed:
    """One contribution per article and witnessed signed position."""

    source: Counter[Witness] = field(default_factory=Counter)
    prefix: Counter[Witness] = field(default_factory=Counter)

    def add(self, page: Training, rule: str) -> None:
        """Count both sets of signed observations for a given three-position plan."""
        vote = page.vote(rule)
        if vote is None:
            return
        x: set[Witness] = set()
        y: set[Witness] = set()
        for i, target in enumerate(page.targets):
            if target.words:
                ordinary = page.sources[i ^ vote]
                key = plan(target.words, ordinary, rule)
                x.update((key, t) for t in ordinary)
                y.update((key, t) for t in target.before)
        self.source.update(x)
        self.prefix.update(y)


def index(counts: Counter[Witness], minimum: int) -> Index:
    """Find the plans supported by a word at this position in enough articles."""
    result: Index = {}
    for (key, term), n in counts.items():
        if n >= minimum:
            result.setdefault(term, set()).add(key)
    return result


def support(table: Index, context: Context) -> Counter[Pattern]:
    """Count distinct positions with an admissible observation."""
    counts: Counter[Pattern] = Counter()
    for term in context:
        counts.update(table.get(term, ()))
    return counts


class Question(NamedTuple):
    """Try every ordinary four-digit position with no access to its actual spelling."""

    row: int
    before: Context
    options: tuple[tuple[int, Context], ...]

    @classmethod
    def ask(cls, row: int, source: Words, prefix: Words) -> Question:
        """Leave the intended site and all other competitors unmarked."""
        prior = window(prefix, len(prefix) + 3, target=True)
        candidates = tuple(
            (i, window(source, i, target=False))
            for i, w in enumerate(source)
            if number.number(w)
        )
        return cls(row, prior, candidates)


def questions(part: str) -> list[Question]:
    """Confirm that intervening on the source values cannot change a visible request."""
    out = []
    for q in number.cohort(part):
        if q.site.pivot >= 3:
            prefix = q.simple[: q.site.pivot - 3]
            one = Question.ask(q.who.row, q.source, prefix)
            two = Question.ask(q.who.row, q.change("exchange"), prefix)
            if one != two:
                raise ValueError("Candidate positions changed after exchange")
            out.append(one)
    return out


class Proposal(NamedTuple):
    """Keep the chosen ordinary position and the generated three-symbol Collection."""

    origin: int
    words: Words


@dataclass(slots=True)
class Choice:
    """Retain a unique best-supported proposal or a reason for passing."""

    support: int = 0
    proposal: Proposal | None = None
    moved: bool = False
    tied: bool = False

    def offer(self, k: int, p: Proposal, *, moved: bool) -> None:
        """Count a movement only if every best witness agreed on moving a word."""
        if k > self.support:
            self.support, self.proposal, self.moved, self.tied = k, p, moved, False
        elif k == self.support:
            self.tied |= self.proposal != p
            self.moved &= moved

    def result(self) -> tuple[str, int, int, int, str]:
        """Publish only actual choices and no arbitrary representatives from ties."""
        if self.tied or self.proposal is None:
            return ("tie" if self.tied else "pass"), -1, self.support, 0, ""
        return (
            "ok",
            self.proposal.origin,
            self.support,
            int(self.moved),
            " ".join(self.proposal.words),
        )


class Reading(NamedTuple):
    """Check the application of the three observed positions to one ordinary origin."""

    words: Words
    moved: bool
    licensed: bool


def apply(key: Pattern, available: dict[int, str], source: Index) -> Reading | None:
    """Use fixed Masses or the observed offsets, keeping movement support explicit."""
    words = []
    moved = False
    licensed = True
    for destination, action in zip(OFFSETS, key, strict=True):
        if isinstance(action, int):
            if action not in available:
                return None
            word = available[action]
            signatures = source.get((action, word))
            licensed &= signatures is not None and key in signatures
            moved |= action != destination
            words.append(word)
        else:
            words.append(action)
    return Reading(tuple(words), moved, licensed)


class Witnesses(NamedTuple):
    """A Collection can be supported from positions in either of two rows."""

    source: Index
    prefix: Index

    @classmethod
    def create(cls, counts: Observed, minimum: int) -> Witnesses:
        """Index only observations meeting the stipulated support requirement."""
        return cls(index(counts.source, minimum), index(counts.prefix, minimum))

    def supply(self, q: Question, name: str) -> dict[str, Choice]:
        """Require at least one supporting ordinary observation under every rule."""
        with_controls = name == PRINCIPAL
        out = {name: Choice()}
        if with_controls:
            out.update({rule: Choice() for rule in EXTRA if rule != "one"})
        prior = support(self.prefix, q.before)
        for position, neighbors in q.options:
            available = dict(neighbors)
            for key, n in support(self.source, neighbors).items():
                text = apply(key, available, self.source)
                if text is None:
                    continue
                proposal = Proposal(position, text.words)
                score = n + prior[key]
                if text.licensed:
                    out[name].offer(score, proposal, moved=text.moved)
                    if with_controls:
                        out["no_prefix"].offer(n, proposal, moved=text.moved)
                        if prior[key]:
                            out["need_prefix"].offer(score, proposal, moved=text.moved)
                if with_controls:
                    out["unlicensed"].offer(score, proposal, moved=text.moved)
        return out


def generate(
    training: list[Training], issues: dict[str, list[Question]]
) -> dict[str, list[Iterable[object]]]:
    """Evaluate the same article sets on every instrumented training treatment."""
    results: dict[str, list[Iterable[object]]] = {part: [] for part in issues}
    for rule in TABLES:
        ledger = Observed()
        for article in training:
            ledger.add(article, rule)
        options = (2, 1) if rule == PRINCIPAL else (2,)
        for minimum in options:
            records = Witnesses.create(ledger, minimum)
            label = rule if minimum == 2 else "one"
            print(label, len(records.source), len(records.prefix), flush=True)
            for part, queries in issues.items():
                for case in queries:
                    for method, choice in records.supply(case, label).items():
                        results[part].append((case.row, method, *choice.result()))
            del records
        del ledger
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=SPLITS)
    args = parser.parse_args()
    batches = {part: questions(part) for part in args.parts}
    for split, records in generate(evidence(), batches).items():
        save(OUT / f"{split}.tsv", tsv(HEADER, records))
