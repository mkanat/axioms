"""Expose the two new forecast tables to supplementary passages, after sealing."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.tables import PG
from ai.training.completion.index import ROOT
from ai.training.lexicon.opposites.continue_pairs import patterns
from ai.training.lexicon.opposites.screen import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.lexicon.opposites.continue_pairs import Key, Pattern


type Table = dict[Key, tuple[int, ...]]
type Signs = dict[int, list[Pattern]]
ABSENT = 2**32 - 1
STANDARD = ("dev", "test")
SOURCES = {
    "articles": STANDARD,
    "speech": STANDARD,
    "pg19": STANDARD,
    "wiki": ("train",),
    "brown": ("train", "dev", "test"),
}


def pair(first: int, second: int) -> int:
    """Compare two issued tokens as a unit. End terminates the request."""
    if not first and second:
        raise ValueError("Writing past End")
    return first << 32 | second


class Writer(NamedTuple):
    """Two attached replies at each licensed position."""

    signs: Signs
    code: dict[str, int]
    one: Table
    two: Table
    short: tuple[str, ...]
    long: tuple[str, ...]


def continuation(needed: set[int]) -> tuple[Table, tuple[str, ...]]:
    """Include the vocabulary of generated second words."""
    two = {}
    with (OUT / "double").open() as f:
        long = tuple(next(f).split()[4:])
        for line in f:
            marker, word, earlier, later, *replies = line.split()
            items = [int(earlier), int(later)]
            for item in replies:
                a, b = map(int, item.split(","))
                needed.update((a, b))
                items.append(pair(a, b))
            two[(int(marker), int(word))] = tuple(items)
    return two, long


def load() -> Writer:
    """Only the vocabulary which could match a position or answer needs an ID."""
    needed = set()
    signs: Signs = defaultdict(list)
    for p in sorted(patterns(), key=lambda r: -len(r.before)):
        needed.update((*p.before, *p.after))
        signs[p.after[-1]].append(p)
    one = {}
    with (OUT / "choices").open() as f:
        short = tuple(next(f).split()[5:])
        for line in f:
            q, x, *values = map(int, line.split())
            one[(q, x)] = tuple(values)
            needed.add(x)
            needed.update(values[3:])
    two, long = continuation(needed)
    with (PG / "index/words").open() as f:
        code = {s.removesuffix("\n"): i for i, s in enumerate(f) if i in needed}
    return Writer(signs, code, one, two, short, long)


def openings(row: tuple[int, ...], signs: Signs) -> Iterator[tuple[int, Key]]:
    """Use visible tokens through each cut and prefer the longest earlier origin."""
    for i, token in enumerate(row):
        if token not in signs:
            continue
        for p in signs[token]:
            j = i - len(p.after)
            k = j - len(p.before)
            if k >= 0 and row[k:j] == p.before and row[j + 1 : i + 1] == p.after:
                yield i + 1, (p.q, row[j])
                break


@dataclass
class Compare:
    """Group changes on the same input by document and by exact prompt."""

    hits: int = 0
    changed: int = 0
    gains: int = 0
    losses: int = 0
    plus: int = 0
    minus: int = 0
    documents: Counter[int] = field(default_factory=Counter)
    forms: Counter[Key] = field(default_factory=Counter)

    def enter(self, doc: int, k: Key, y: int, answer: int, controls: Key) -> None:
        """Keep paired comparisons with literal and suffix priorities."""
        first, suffix = controls
        hit = y == answer
        self.hits += hit
        self.changed += y != first
        self.plus += hit and y != suffix
        self.minus += not hit and suffix == answer
        score = hit - (first == answer)
        if score:
            self.gains += score > 0
            self.losses += score < 0
            self.documents[doc] += score
            self.forms[k] += score

    def final(self) -> Iterator[int]:
        """Report net gains and losses without treating repeated uses as independent."""
        yield from (self.hits, self.changed, self.gains, self.losses)
        for t in (self.documents, self.forms):
            yield sum(n > 0 for n in t.values())
            yield sum(n < 0 for n in t.values())
        yield from (self.plus, self.minus)


@dataclass
class Panel:
    """Record every forecast on the same set of eligible positions."""

    documents: set[int] = field(default_factory=set)
    forms: set[Key] = field(default_factory=set)
    n: int = 0
    scores: dict[str, Compare] = field(default_factory=lambda: defaultdict(Compare))

    def enter(self, doc: int, k: Key, answer: int, choices: dict[str, int]) -> None:
        """Keep the unrestricted literal control first."""
        self.n += 1
        self.documents.add(doc)
        self.forms.add(k)
        first = next(iter(choices.values()))
        for name, y in choices.items():
            self.scores[name].enter(doc, k, y, answer, (first, choices["suffix"]))

    def records(self) -> Iterator[str]:
        """Summarize head-to-head changes for each method."""
        for name, s in self.scores.items():
            yield " ".join(
                map(
                    str,
                    (name, self.n, len(self.documents), len(self.forms), *s.final()),
                )
            )


@dataclass
class Report:
    """Separate one-token and two-token questions before any scoring."""

    data: dict[tuple[str, str], Panel] = field(
        default_factory=lambda: defaultdict(Panel)
    )

    def enter(self, doc: int, k: Key, first: int, second: int, writer: Writer) -> None:
        """Make no restrictions on the actual answer, including the first extension."""
        if k not in writer.one:
            return
        ties, earlier, extend, *words = writer.one[k]
        single = dict(zip(writer.short, words, strict=True))
        self.data[("one", "all")].enter(doc, k, first, single)
        self.data[("one", "prior" if earlier else "no_prior")].enter(
            doc, k, first, single
        )
        if ties > 1:
            self.data[("one", "tie")].enter(doc, k, first, single)
            self.data[("one", "tie_prior" if earlier else "tie_suffix")].enter(
                doc, k, first, single
            )
        if extend:
            self.data[("one", "extend")].enter(doc, k, first, single)
        if k in writer.two:
            short, long, *joint = writer.two[k]
            if short != earlier or bool(extend) == bool(short):
                raise ValueError("Inconsistent interval")
            double = dict(zip(writer.long, joint, strict=True))
            answer = pair(first, second)
            for panel in (
                "all",
                "prior" if short else "no_prior",
                "longer" if long else "no_longer",
            ):
                self.data[("two", panel)].enter(doc, k, answer, double)
            self.data[("one", "short")].enter(doc, k, first, single)
        else:
            self.data[("one", "other")].enter(doc, k, first, single)


def read(name: str, splits: Sequence[str], writer: Writer) -> Iterator[str]:
    """Preserve turns, individual articles and complete books as separate documents."""
    cases: dict[str, Report] = defaultdict(Report)
    doc = 0
    for split in splits:
        base = ROOT / name / split
        previous = None
        tokens = rows = 0
        with (
            base.with_suffix(".txt").open() as source,
            base.with_suffix(".ids").open() as ids,
        ):
            for line, identity in zip(source, ids, strict=True):
                if name == "speech" or identity != previous:
                    doc += 1
                previous = identity
                row = tuple(writer.code.get(w, ABSENT) for w in line.casefold().split())
                tokens += len(row)
                rows += 1
                for cut, k in openings(row, writer.signs):
                    first = row[cut] if cut < len(row) else 0
                    second = row[cut + 1] if cut + 1 < len(row) else 0
                    cases[split].enter(doc, k, first, second, writer)
                    if len(splits) > 1:
                        cases["combined"].enter(doc, k, first, second, writer)
        print(name, split, rows, tokens, "cumulative documents", doc)
    for split, report in cases.items():
        for (size, panel), counts in sorted(report.data.items()):
            for row in counts.records():
                yield f"{name} {split} {size} {panel} {row}"


if __name__ == "__main__":
    writer = load()
    with (OUT / "unseen.txt").open("w") as out:
        print(
            "source split words panel method n docs forms hits changed gains losses docs_plus docs_minus forms_plus forms_minus vs_suffix_plus vs_suffix_minus",
            file=out,
        )
        for name, splits in SOURCES.items():
            for row in read(name, splits, writer):
                print(row, file=out)
