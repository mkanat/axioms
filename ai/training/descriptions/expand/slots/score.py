"""Score the conditional position, complete marker and unconditional continuation separately."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, fields
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.descriptions.expand import cards, inputs, judge, ledger
from ai.training.descriptions.expand.slots import issue

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.expand.inputs import Words

type Answers = dict[str, Words]


class Problem(NamedTuple):
    """One visible description and its evaluation side."""

    key: str
    opening: Words
    d: Words
    target: Words
    groups: list[str]


def challenge(symbols: issue.Symbols) -> Iterator[Problem]:
    """Read the withheld targets of the independently authored prompts."""
    counts: Counter[str] = Counter()
    repeated: dict[tuple[Words, Words], list[Words]] = defaultdict(list)
    for path in issue.PAPERS:
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                key, title, brief, text, kind = line.rstrip("\n").split("\t")
                name = tuple(tokenize(title).casefold().split())
                d = tuple(tokenize(brief).casefold().split())
                goal = tuple(tokenize(text).casefold().split())
                expected = goal[len(name) : -len(d) - 1]
                if symbols.encode(expected) < 0 or goal != (
                    *name,
                    *expected,
                    *d,
                    symbols.last,
                ):
                    raise ValueError("Invalid target " + key)
                groups = [kind]
                if kind == "ambiguous":
                    repeated[(name, d)].append(expected)
                else:
                    groups.extend(("clear", key[0]))
                counts[kind] += 1
                yield Problem(key, name, d, goal[len(name) :], groups)
    if (
        len(counts) != 5
        or set(counts.values()) != {16}
        or len(repeated) != 8
        or any(len(set(values)) != 2 for values in repeated.values())
    ):
        raise ValueError("Incomplete challenge or unmatched identical prompts")


def real(part: str) -> Iterator[Problem]:
    """Keep each two-position request, including those outside the small choice."""
    for art in judge.articles(part, 2):
        groups = ["eligible"]
        if art.name == art.body[:2]:
            groups.append("title")
        yield Problem(str(art.number), art.body[:2], art.d, art.body[2:], groups)


def proposals(
    dest: Path, source: Path, symbols: issue.Symbols
) -> Iterator[tuple[str, Answers, cards.Answer]]:
    """Associate each request with the earlier statement proposal."""
    history = cards.answers(source / "width_modal" / "both.tsv")
    with (dest / "elected.tsv").open(encoding="ascii") as stream:
        rows = csv.DictReader(stream, delimiter="\t")
        for i, (row, baseline) in enumerate(zip(rows, history, strict=True)):
            if int(row.pop("index")) != i:
                raise ValueError("Missing decision")
            yield (
                baseline.page,
                {name: symbols.decode(int(c)) for name, c in row.items()},
                baseline,
            )


@dataclass(slots=True)
class Totals:
    """Count paired changes on the same question."""

    n: int = 0
    first: int = 0
    first_up: int = 0
    first_down: int = 0
    pair: int = 0
    pair_up: int = 0
    pair_down: int = 0

    def add(self, correct: Words, a: Words, b: Words) -> None:
        """Compare the first position and both observed positions including absence."""
        x, y = a[:1] == correct[:1], b[:1] == correct[:1]
        self.n += 1
        self.first += x
        self.first_up += x and not y
        self.first_down += y and not x
        self.pair += a == correct
        self.pair_up += a == correct and b != correct
        self.pair_down += b == correct and a != correct


type Summary = dict[tuple[str, str, str], Totals]


def restricted(
    counts: Summary, q: Problem, s: issue.Symbols, slate: Answers, *, authored: bool
) -> None:
    """Include a question only when the author actually supplied one of the four."""
    # With authored targets the boundary is known, even when D itself
    # begins with one of the two permitted second Masses.
    correct = q.target[: -len(q.d) - 1] if authored else s.actual(q.target)
    if not correct:
        return
    groups = q.groups.copy()
    if not authored:
        if q.target[len(correct) : len(correct) + len(q.d)] == q.d:
            groups.append("immediate")
        groups.extend(("first_" + correct[0], "marker_" + "_".join(correct)))
        slate = {k: s.actual(w) for k, w in slate.items()}
    else:
        groups.append(q.groups[0] + "_" + correct[0])
    for group in groups:
        for method, value in slate.items():
            counts[(group, method, "prose")].add(correct, value, slate["prose"])
        for base in ("common", "prior", "inside", "reverse", "opposite", "prose_axes"):
            counts[(group, "cross", base)].add(correct, slate["cross"], slate[base])


def complete(
    counts: judge.Panels,
    q: Problem,
    s: issue.Symbols,
    slate: Answers,
    original: cards.Answer,
) -> None:
    """Change a single proposed position, including cases where the author is outside the four."""
    before = judge.grade(original, q.target)
    available = original.tokens[:1] and original.tokens[0] in s.first
    for method in (
        "common",
        "head",
        "inside",
        "end",
        "prose",
        "joint",
        "cross",
        "cross_end",
        "cross_head",
        "reverse",
        "opposite",
    ):
        answer = before
        if available:
            a = original._replace(tokens=(*slate[method][:1], *original.tokens[1:]))
            answer = judge.grade(a, q.target)
            counts.cells[("offered", method, "reciprocal")].add(answer, before)
        counts.cells[("all", method, "reciprocal")].add(answer, before)


def assess(part: str) -> None:
    """Use no hidden material until the elections are complete."""
    folder = issue.ROOT / part
    s = issue.candidates()
    fresh = part == "missing"
    source = folder if fresh else inputs.WORK / part / "2"
    values = proposals(folder, source, s)
    tasks = challenge(s) if fresh else real(part)
    prior = None if fresh else ledger.read(source / "primary.ledger")
    words = [] if fresh else cards.vocabulary(inputs.index(), source)
    seen: dict[tuple[Words, Words], Answers] = {}
    stats: Summary = defaultdict(Totals)
    counts = judge.Panels()
    for n, (q, (key, slate, original)) in enumerate(zip(tasks, values, strict=True)):
        if key != q.key or original.tokens[-len(q.d) - 1 :] != (*q.d, s.last):
            raise ValueError("Unaligned answers")
        slate["prior"] = original.tokens[: -len(q.d) - 1]
        if prior is not None:
            row = next(prior)
            if row.n != n or row.k != 2:
                raise ValueError("Misaligned continuation")
            a = row.proposals["reciprocal"].answer(words, key, 2)
            complete(counts, q, s, slate, a)
            slate["reciprocal"] = a.tokens[:2]
        elif seen.setdefault((q.opening, q.d), slate) != slate:
            raise ValueError("Same visible words produced different answers")
        restricted(stats, q, s, slate, authored=fresh)
    if prior is not None:
        if next(prior, None):
            raise ValueError("Unused completion")
        counts.save(folder / "changes.tsv")
    with (folder / "choices.tsv").open("w", encoding="utf-8", newline="") as stream:
        out = csv.writer(stream, delimiter="\t", lineterminator="\n")
        names = [x.name for x in fields(Totals)]
        out.writerow(("group", "method", "versus", *names))
        for key, result in sorted(stats.items()):
            out.writerow((*key, *(getattr(result, x) for x in names)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("part", choices=issue.PARTS)
    assess(p.parse_args().part)
