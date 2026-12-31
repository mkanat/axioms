"""Separate alternative readings of an actual paragraph across independent sessions."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.prefix.index import HERE
from ai.training.bridges.prefix.requests import WORK
from ai.training.bridges.prefix.score import records
from ai.training.completion.evaluate import key
from ai.training.completion.index import Index
from ai.training.interiors.display import parse

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.bridges.prefix.score import Scored

BLIND = WORK / "blind"
SAVED = Path(__file__).with_name("grades.tsv")
PANELS = (("earlier", "last"), ("align0", "earlier"), ("swap0", "earlier"))
NAMES = ("a", "b")
LETTERS = "AMGX"
type Votes = dict[str, tuple[str, str]]


class Passage(NamedTuple):
    """One short passage with an explicit limit only if it actually ends."""

    start: str
    addition: str

    def tag(self) -> str:
        """Identify the two displayed strings with no other information."""
        return key(self.start + "\t" + self.addition)

    def show(self) -> str:
        """Give no indication of who wrote the proposed continuation."""
        return "\t".join((self.tag(), *self))


class Panel(NamedTuple):
    """Two different completions along with the withheld text for calibration."""

    first: str
    second: str
    source: str
    row: int
    cut: int
    items: tuple[Passage, ...]


def show(t: Index, example: Scored, method: str) -> Passage:
    """Display the same opening as the writer saw, with all original spellings."""
    words = example.query
    if method == "reference":
        line = (*words.actual, "<end>")[:6]
    else:
        line = tuple(t.words[i] if i else "<end>" for i in example.guesses[method])
    return Passage(" ".join(words.words), " ".join(line))


def choose(
    cases: Iterable[Scored], first: str, second: str, limit: int = 120
) -> Iterator[Scored]:
    """Draw disagreements by document and position before comparing to the answer."""

    def identifier(q: Scored) -> str:
        c = q.query
        return key(f"dispute/{first}/{second}/{c.source}/{c.row}/{c.cut}")

    eligible = [q for q in cases if q.guesses[first] != q.guesses[second]]
    print(first, second, len(eligible), "different endings")
    taken: set[tuple[str, ...]] = set()
    for example in sorted(eligible, key=identifier):
        opening = example.query.words
        if opening in taken:
            continue
        taken.add(opening)
        yield example
        if len(taken) == limit:
            break


def selected() -> list[Panel]:
    """Match each condition separately to the author and to its rival."""
    t = Index(HERE)
    data = list(records("pg19", "test", Counter()))
    result = []
    for a, b in PANELS:
        for chosen in choose(data, a, b):
            c = chosen.query
            items = tuple(show(t, chosen, name) for name in (a, b, "reference"))
            result.append(Panel(a, b, c.source, c.row, c.cut, items))
    return result


def distinct(cases: list[Panel]) -> set[Passage]:
    """Reuse a grade only for an identical displayed passage."""
    items = {p for c in cases for p in c.items}
    if len(items) != len({p.tag() for p in items}):
        raise ValueError("Conflicting display identities")
    return items


def packets(items: set[Passage], name: str, parts: int = 16) -> dict[str, list[str]]:
    """Keep every session blind to other endings of the same prompt."""
    groups: dict[str, list[Passage]] = defaultdict(list)
    for pair in items:
        groups[pair.start].append(pair)
    batches: dict[str, list[str]] = {f"{name}{i:02d}": [] for i in range(parts)}
    for start in sorted(groups, key=lambda p: (-len(groups[p]), key(name + p))):
        receivers = sorted(batches, key=lambda k: (len(batches[k]), key(k + start)))
        choices = sorted(groups[start], key=lambda p: key(name + p.tag()))
        if len(receivers) < len(choices):
            raise ValueError("Insufficient distinct readers")
        for p, b in zip(choices, receivers, strict=False):
            batches[b].append(p.show())
    for code, lines in batches.items():
        lines.sort(key=lambda s: key(code + s))
    return batches


def present(
    items: set[Passage],
    *,
    gather: bool,
    folder: Path = BLIND,
    saved: Path = SAVED,
    parts: int = 16,
) -> None:
    """Make blinded displays or gather previously completed ones."""
    folder.mkdir(parents=True, exist_ok=True)
    results: list[dict[str, str]] = []
    for name in NAMES:
        votes = {}
        for n, lines in packets(items, name, parts).items():
            text = "\n".join(lines) + "\n"
            printed = folder / (n + ".tsv")
            if gather:
                if printed.read_text(encoding="utf-8") != text:
                    raise ValueError("Changed packet")
                labels = (
                    (folder / (n + ".ratings")).read_text(encoding="utf-8").splitlines()
                )
                votes.update(parse(labels, {s.split()[0] for s in lines}, LETTERS))
            else:
                printed.write_text(text, encoding="utf-8")
        results.append(votes)
    if gather:
        a, b = results
        with saved.open("w", encoding="utf-8") as f:
            for k in sorted(a):
                f.write(f"{k}\t{a[k]}\t{b[k]}\n")


def decisions(items: set[Passage], saved: Path = SAVED) -> Votes:
    """Rebuild display keys, testing the saved identifiers for exact equality."""
    raw = saved.read_text(encoding="utf-8").splitlines()
    ids = {p.tag() for p in items}
    columns = [
        parse([s.split()[0] + "\t" + s.split()[j] for s in raw], ids, LETTERS)
        for j in (1, 2)
    ]
    return {k: (columns[0][k], columns[1][k]) for k in ids}


def summarize(cases: list[Panel], votes: Votes) -> None:
    """Count agreements, paired differences and the author's own continuation."""
    print("agreed", sum(a == b for a, b in votes.values()), "of", len(votes))
    print(Counter(votes.values()))
    for a, b in PANELS:
        data = [c for c in cases if (c.first, c.second) == (a, b)]
        books = Counter(c.source for c in data)
        results: Counter[str] = Counter()
        for c in data:
            marks = [votes[p.tag()] for p in c.items]
            passed = [v == ("A", "A") for v in marks]
            for name, v, ok in zip((a, b, "reference"), marks, passed, strict=True):
                results[name] += ok
                results[name + "_form"] += set(v) <= set("AM")
                results[name + "_either"] += "A" in v
                results[name + "_x"] += "X" in v
            results["wins"] += passed[0] and not passed[1]
            results["losses"] += passed[1] and not passed[0]
        print(a, b, len(data), len(books), books.most_common(1), dict(results))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--make", action="store_true")
    mode.add_argument("--gather", action="store_true")
    args = cli.parse_args()
    rows = selected()
    pairs = distinct(rows)
    print(len(rows), "cases", len(pairs), "distinct readings")
    if args.make or args.gather:
        present(pairs, gather=args.gather)
    if not args.make:
        summarize(rows, decisions(pairs))
