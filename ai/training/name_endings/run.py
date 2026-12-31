"""Use witnessed positions to continue the first Mass of an English name."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.encyclopedia import tokenize
from ai.training.name_endings.forms import LOWER, OUT, SOURCE, UPPER, read
from ai.training.name_endings.gaps import load
from ai.training.name_endings.prompts import MAX_SIZE

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence
    from pathlib import Path

    from ai.training.name_endings.gaps import Span

LIMIT = 512
WIDTH = 6
WINDOW = 40


class Observation(NamedTuple):
    """An occurrence of the first Mass and its visible surroundings in training."""

    at: int
    row: int
    cap: Span
    gap: Span
    initials: str
    left: Span
    earlier: frozenset[int]


def draw(values: Sequence[int], limit: int) -> Iterator[int]:
    """Retain a deterministic spread across the index order."""
    if len(values) <= limit:
        yield from values
    else:
        for i in range(limit):
            yield values[i * (len(values) - 1) // (limit - 1)]


def following(
    index: Index,
    forms: Sequence[int],
    at: int,
    stop: int,
    gaps: frozenset[Span],
) -> tuple[Span, Span, str]:
    """Continue to a final capital, allowing intervals discovered elsewhere."""
    text = index.text
    edge = min(at + MAX_SIZE, stop)
    pos = at + 1
    while pos < edge and forms[pos] == UPPER:
        pos += 1
    cap = tuple(text[at + 1 : pos])
    end = pos
    while pos < edge:
        if forms[pos] == UPPER:
            if end != pos and tuple(text[end:pos]) not in gaps:
                break
            end = pos + 1
        elif forms[pos] != LOWER:
            break
        pos += 1
    letters = "".join(
        index.words[text[k]][0] for k in range(at, end) if forms[k] == UPPER
    )
    return cap, tuple(text[at + 1 : end]), letters


def observations(
    index: Index,
    forms: Sequence[int],
    head: int,
    gaps: frozenset[Span],
    limit: int = LIMIT,
) -> list[Observation]:
    """Keep one uppercase occurrence per sampled training article."""
    rows: set[int] = set()
    result: list[Observation] = []
    for at in sorted(draw(index.witnesses([head], 1), limit)):
        if forms[at] != UPPER:
            continue
        row = index.row(at)
        if row in rows:
            continue
        rows.add(row)
        start, stop = index.starts[row : row + 2]
        cap, gap, initials = following(index, forms, at, stop - 1, gaps)
        left = index.text[max(start, at - WINDOW) : at]
        result.append(
            Observation(
                at, row, cap, gap, initials, tuple(left[-WIDTH:][::-1]), frozenset(left)
            )
        )
    return result


def cues(index: Index, context: Sequence[int]) -> frozenset[int]:
    """Return the four least frequent known alphabetic Masses before the head."""
    known = {w for w in context if w > 0 and index.words[w].isalpha()}
    return frozenset(sorted(known, key=lambda w: (index.frequency(w), w))[:4])


def common(items: Iterable[Span]) -> Span:
    """Use distinct-document counts and then first observation."""
    counts = Counter(items)
    return counts.most_common(1)[0][0] if counts else ()


@dataclass
class Voting:
    """Resolve competing answers by counts at increasingly specific positions."""

    margin: Counter[Span]
    evidence: Counter[tuple[int, Span]]

    def add(self, candidate: Span, matches: int) -> None:
        """When a row satisfies k positions it also supports smaller counts."""
        for strength in range(1, matches + 1):
            self.evidence[(strength, candidate)] += 1

    def choice(self, fallback: Span, required: int = 2) -> Span:
        """Require more than one occurrence before overruling the modal answer."""
        eligible = (k for k, n in self.evidence.items() if n >= required)
        best = max(
            eligible,
            key=lambda k: (k[0], self.evidence[k], self.margin[k[1]]),
            default=(0, fallback),
        )
        return best[1]


def matches(expected: Span, actual: Span) -> tuple[int, int]:
    """Count both the initial run and all exact signed agreements."""
    run = score = 0
    for i, (x, y) in enumerate(zip(expected, actual, strict=False)):
        if x == y:
            score += 1
            run += run == i
    return run, score


def permit(rows: list[Observation]) -> list[Span]:
    """Accept an insertion if other occurrences usually continue that way."""
    total = Counter(row.cap for row in rows)
    extra = Counter(row.cap for row in rows if row.gap != row.cap)
    return [
        row.gap
        if extra[row.cap] >= 2 and 2 * extra[row.cap] > total[row.cap]
        else row.cap
        for row in rows
    ]


def branch(items: list[tuple[Span, int]], *, binary: bool) -> Span:
    """Decide the next position, retaining just the rows that agree."""
    position: list[int] = []
    while items:
        if binary:
            stops = Voting(Counter(), Counter())
            for span, score in items:
                option = (1,) if span else ()
                stops.margin[option] += 1
                stops.add(option, score)
            if not stops.choice(stops.margin.most_common(1)[0][0]):
                break
            items = [(s, k) for s, k in items if s]
        column = Voting(Counter(), Counter())
        for span, score in items:
            next_word = span[:1]
            column.margin[next_word] += 1
            column.add(next_word, score)
        winner = column.choice(column.margin.most_common(1)[0][0])
        if not winner:
            break
        position.extend(winner)
        items = [(s[1:], k) for s, k in items if s[:1] == winner]
    return tuple(position)


class Table:
    """All row and Collection evidence for a single head, with no source titles."""

    def __init__(self, rows: list[Observation]) -> None:
        """Prepare a reusable table of independent witnesses under each origin."""
        self.rows = rows
        self.counts = Counter(row.gap for row in rows)
        self.caps = Counter(row.cap for row in rows)
        self.permitted = permit(rows)
        self.recurrent = Counter(self.permitted)
        self.modal = common(row.gap for row in rows)
        self.baselines = {
            "stop": (),
            "one": common(row.gap[:1] for row in rows if row.gap),
            "caps": common(row.cap for row in rows),
            "modal": self.modal,
            "frequent": common(self.permitted),
        }

    def propose(self, index: Index, context: Sequence[int]) -> dict[str, Span]:
        """Score possible endings from the head and its visible left context."""
        expected = tuple(context[-WIDTH:][::-1])
        rotated = expected[1:] + expected[:1]
        words = frozenset(expected)
        themes = cues(index, context)
        votes = {
            method: Voting(self.counts, Counter())
            for method in (
                "consecutive",
                "signed",
                "rotated",
                "unordered",
                "earlier",
                "joint",
                "distinct",
                "nearby",
            )
        }
        votes["without_gaps"] = Voting(self.caps, Counter())
        votes["licensed"] = Voting(self.recurrent, Counter())
        levels: list[tuple[Span, int]] = []
        rest = themes.difference(words)
        for row, selected in zip(self.rows, self.permitted, strict=True):
            nearest, score = matches(expected, row.left)
            overlap = len(themes.intersection(row.earlier))
            local = len(words.intersection(row.left))
            votes["consecutive"].add(row.gap, nearest)
            votes["signed"].add(row.gap, score)
            votes["rotated"].add(row.gap, matches(rotated, row.left)[1])
            votes["unordered"].add(row.gap, local)
            votes["earlier"].add(row.gap, overlap)
            votes["joint"].add(row.gap, score + overlap)
            votes["distinct"].add(row.gap, score + len(rest.intersection(row.earlier)))
            votes["nearby"].add(row.gap, local + overlap)
            votes["without_gaps"].add(row.cap, score + overlap)
            votes["licensed"].add(selected, score + overlap)
            levels.append((selected, score + overlap))
        base = {
            "without_gaps": self.baselines["caps"],
            "licensed": self.baselines["frequent"],
        }
        return {
            **self.baselines,
            **{k: v.choice(base.get(k, self.modal)) for k, v in votes.items()},
            "single": votes["joint"].choice(self.modal, 1),
            "column": branch(levels, binary=False),
            "binary": branch(levels, binary=True),
        }


def show(index: Index, words: list[str], table: Table) -> None:
    """Print competing completions with start and end evidence."""
    ids = index.encode(words)
    print("Observed", len(table.rows), "training rows")
    for mode, ending in table.propose(index, ids[:-1]).items():
        if mode in {"licensed", "column", "binary", "frequent"}:
            options = table.permitted
        elif mode in {"caps", "without_gaps"}:
            options = [r.cap for r in table.rows]
        elif mode == "one":
            options = [r.gap[:1] for r in table.rows]
        else:
            options = [r.gap for r in table.rows]
        count = options.count(ending)
        sample = [
            r.row for r, v in zip(table.rows, options, strict=True) if v == ending
        ][:3]
        print(
            mode,
            " ".join([words[-1], *(index.words[i] for i in ending)]),
            "[END]",
            count,
            sample,
        )


def batch(
    index: Index, forms: Sequence[int], root: Path, split: str, limit: int
) -> None:
    """Write all guesses before comparing them to any answers."""
    # Group prefixes by head so all share the same training inventory.
    queries: dict[int, list[tuple[int, list[int]]]] = defaultdict(list)
    with (root / f"{split}.txt").open(encoding="utf-8") as prompts:
        for i, prefix in enumerate(prompts):
            ids = index.encode(prefix.split())
            queries[ids[-1]].append((i, ids[:-1]))
    result: list[str] = [""] * sum(map(len, queries.values()))
    header = ""
    gaps = load(index, root, 16)
    inventory = root / f"{split}-{limit}.offers"
    with inventory.open("w", encoding="utf-8") as registry:
        for n, (head, cases) in enumerate(queries.items(), 1):
            table = Table(observations(index, forms, head, gaps, limit))
            for proposal, count in table.counts.items():
                registry.write(f"{head}\t{' '.join(map(str, proposal))}\t{count}\n")
            for i, context in cases:
                answers = table.propose(index, context)
                if not header:
                    header = "\t".join(answers)
                result[i] = "\t".join(
                    " ".join(index.words[k] for k in a) for a in answers.values()
                )
            if n % 2000 == 0:
                print(n, len(queries), flush=True)
    dest = root / f"{split}-{limit}.tsv"
    dest.write_text(header + "\n" + "\n".join(result) + "\n", encoding="utf-8")


def main() -> None:
    """Run on an unlabelled panel or look up one proposed name."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=LIMIT)
    select = parser.add_mutually_exclusive_group(required=True)
    select.add_argument("--split", choices=["dev", "test"])
    select.add_argument("--prompt", nargs="+")
    args = parser.parse_args()
    if args.limit < 2:
        parser.error("Use a limit of at least two witnesses")
    index = Index(SOURCE / "index")
    with read(OUT / "forms") as forms:
        if args.split:
            batch(index, memoryview(forms), OUT, args.split, args.limit)
        else:
            for text in args.prompt:
                words = tokenize(text).split()
                head = index.encode(words)[-1]
                rows = observations(
                    index, memoryview(forms), head, load(index, OUT, 16), args.limit
                )
                show(index, words, Table(rows))


if __name__ == "__main__":
    main()
