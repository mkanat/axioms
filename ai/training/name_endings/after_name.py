"""Use an inferred Collection as the origin in other training introductions."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.name_endings.forms import OUT, SOURCE, UPPER, read
from ai.training.name_endings.gaps import load
from ai.training.name_endings.run import (
    WIDTH,
    WINDOW,
    Voting,
    cues,
    draw,
    following,
    matches,
    observations,
)
from ai.training.name_endings.successor import RULES, references

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.name_endings.gaps import Span

BLANK = -2
METHODS = (
    "head",
    "last",
    "whole",
    "head_local",
    "last_local",
    "whole_local",
    "restored",
)


class Query(NamedTuple):
    """The index and preceding words, independent of any reference."""

    key: int
    earlier: Span


class Other(NamedTuple):
    """A single use of a proposed origin in other prose."""

    row: int
    at: int
    next_id: int
    left: Span
    earlier: frozenset[int]


def prompts(index: Index, split: str, cap: int) -> Iterator[tuple[Span, Query]]:
    """Use only the unlabelled prefixes and earlier guesses."""
    with (
        (OUT / f"{split}.txt").open(encoding="utf-8") as visible,
        (OUT / f"{split}-{cap}.tsv").open(encoding="utf-8") as names,
    ):
        column = next(names).split().index("joint")
        for i, (prefix, values) in enumerate(zip(visible, names, strict=True)):
            addition = values.rstrip("\n").split("\t")[column]
            ids = index.encode(prefix.split())
            word = (ids[-1], *index.encode(addition.split()))
            yield word, Query(i, tuple(ids[:-1]))


def midway(positions: Sequence[int], cap: int) -> Iterator[int]:
    """Look midway between the original sample points when using one Mass."""
    n = len(positions)
    if n <= cap:
        yield from positions
    else:
        for i in range(cap):
            yield positions[(2 * i + 1) * (n - 1) // (2 * cap)]


class External:
    """Keep the training rows that helped infer this name out of every vote."""

    def __init__(
        self, index: Index, forms: Sequence[int], gaps: frozenset[Span], cap: int
    ) -> None:
        """Prepare common observations once per prefix ending."""
        self.index = index
        self.forms = forms
        self.gaps = gaps
        self.cap = cap
        self.excluded: set[int] = set()

    def exclude(self, head: int) -> None:
        """Set aside every row available at the original name decision."""
        self.excluded = {
            x.row
            for x in observations(self.index, self.forms, head, self.gaps, self.cap)
        }

    def rows(self, name: Span, *, infer_end: bool = False) -> list[Other]:
        """Take the next Mass from a full spelling or from its first or last Mass."""
        data, starts = self.index.text, self.index.starts
        anchors = self.index.witnesses(name, min(len(name), 3))
        points = (
            midway(anchors, self.cap) if len(name) == 1 else draw(anchors, self.cap)
        )
        seen = self.excluded.copy()
        found = []
        for pos in sorted(points):
            start = pos + 1 - len(name)
            if start < 0 or self.forms[pos] != UPPER or self.forms[start] != UPPER:
                continue
            if len(name) > 3 and tuple(data[start : pos + 1]) != name:
                continue
            row = self.index.row(pos)
            if row in seen:
                continue
            seen.add(row)
            before = data[max(starts[row], start - WINDOW) : start]
            end = pos
            if infer_end:
                _, continuation, _ = following(
                    self.index, self.forms, start, starts[row + 1] - 1, self.gaps
                )
                end = start + len(continuation)
            found.append(
                Other(
                    row,
                    end,
                    data[end + 1],
                    tuple(before[-WIDTH:][::-1]),
                    frozenset(before),
                )
            )
        return found


class Votes:
    """Compare the most frequent occupant with a context-specific one."""

    def __init__(self, records: list[Other]) -> None:
        """Use all observations to settle ties."""
        self.records = records
        self.counts: Counter[Span] = Counter((r.next_id,) for r in records)
        self.modal = self.counts.most_common(1)[0][0] if self.counts else (BLANK,)

    def predict(self, expected: Span, prior: frozenset[int]) -> int:
        """Align the positions immediately to the left of the current origin."""
        vote = Voting(self.counts, Counter())
        for row in self.records:
            level = matches(expected, row.left)[1] + len(
                prior.intersection(row.earlier)
            )
            vote.add((row.next_id,), level)
        return vote.choice(self.modal)[0]


def predict(index: Index, forms: Sequence[int], split: str, cap: int) -> None:
    """Generate additional observations without seeing labels or successors."""
    groups: dict[int, dict[Span, list[Query]]] = defaultdict(dict)
    length = 0
    for word, query in prompts(index, split, cap):
        groups[word[0]].setdefault(word, []).append(query)
        length += 1
    data = External(index, forms, load(index, OUT, 16), cap)
    result = [""] * length
    for n, (head, questions) in enumerate(groups.items(), 1):
        data.exclude(head)
        first = Votes(data.rows((head,), infer_end=True))
        for spelling, cases in questions.items():
            last = Votes(data.rows(spelling[-1:]))
            exact = last if len(spelling) == 1 else Votes(data.rows(spelling))
            options = (first, last, exact)
            base = [v.modal[0] for v in options]
            amounts = [len(v.records) for v in options]
            for question in cases:
                positions = tuple(question.earlier[-WIDTH:][::-1])
                prior = cues(index, question.earlier)
                local = [
                    first.predict(positions, prior),
                    last.predict(positions, prior),
                ]
                local.append(
                    local[1] if exact is last else exact.predict(positions, prior)
                )
                if len(spelling) == 1:
                    local.append(local[1])
                else:
                    full = question.earlier + spelling[:-1]
                    local.append(last.predict(full[-WIDTH:][::-1], cues(index, full)))
                result[question.key] = "\t".join(map(str, [*base, *local, *amounts]))
        if n % 2000 == 0:
            print(n, len(groups), flush=True)
    (OUT / f"{split}-{cap}.other").write_text(
        "\n".join(result) + "\n", encoding="utf-8"
    )


class Answer(NamedTuple):
    """A reference and all proposals, including controls."""

    panel: str
    exact: bool
    usable: bool
    word: int
    kind: str
    output: dict[str, int]


def answers(index: Index, split: str, cap: int) -> Iterator[Answer]:
    """Check target boundaries only after both stages have made their decisions."""
    with (
        (OUT / f"{split}-{cap}.other").open(encoding="utf-8") as more,
        (OUT / f"{split}-{cap}.end").open(encoding="utf-8") as initial,
    ):
        for (name, _), row, line, reference in zip(
            prompts(index, split, cap),
            more,
            initial,
            references(index, split),
            strict=True,
        ):
            values = list(map(int, row.split()))
            estimates = dict(zip(METHODS, values[:-3], strict=True))
            raw = line.rstrip("\n").split("\t")
            for method in ("raw", "spelling", "edge"):
                candidate = tuple(map(int, raw[RULES.index(method)].split()))
                offset = len(name) - 1
                estimates[method] = (
                    candidate[offset]
                    if len(candidate) > offset and candidate[:offset] == name[1:]
                    else BLANK
                )
            edge = tuple(map(int, raw[RULES.index("edge")].split()))
            if edge[: len(name) - 1] != name[1:]:
                raise ValueError("Inconsistent spelling across the two runs")
            next_id = estimates["edge"]
            estimates.update(
                {
                    "comma": index.ids[","],
                    "period": index.ids["."],
                    "end": 0,
                    "edge": next_id,
                    "fallback": estimates["whole_local"] if values[-1] else next_id,
                }
            )
            width = len(reference.title)
            match = name[1:] == reference.following[: width - 1]
            kind = reference.group
            group = (
                "letters" if kind == "letters" else "short" if width == 1 else "long"
            )
            yield Answer(
                group,
                match,
                min(values[-3:]) >= 2,
                reference.following[width - 1],
                reference.kind,
                estimates,
            )


def score(index: Index, split: str, cap: int) -> None:
    """Measure endpoint accuracy and the effect of changing origins."""
    path = OUT / f"{split}-{cap}.other"
    print("Predictions", sha256(path.read_bytes()).hexdigest())
    counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    columns = (
        *METHODS,
        "comma",
        "period",
        "end",
        "raw",
        "spelling",
        "edge",
        "fallback",
    )
    for answer in answers(index, split, cap):
        if not answer.exact:
            continue
        panels = ["exact", answer.kind]
        if answer.usable:
            panels.extend(["matched", "matched_" + answer.kind])
        for group in panels:
            totals = counts[(answer.panel, group)]
            totals["n"] += 1
            for method, given in answer.output.items():
                totals[method] += given == answer.word
            known = answer.output["whole_local"]
            current = answer.output["edge"]
            totals["available"] += known != BLANK
            totals["gain"] += known == answer.word and current != answer.word
            totals["loss"] += (
                known not in {answer.word, BLANK} and current == answer.word
            )
    print("kind comparison n", *columns, "available gain loss")
    for label, totals in sorted(counts.items()):
        print(
            *label, *(totals[k] for k in ("n", *columns, "available", "gain", "loss"))
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--limit", type=int, default=2048)
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    book = Index(SOURCE / "index")
    if args.score:
        score(book, args.split, args.limit)
    else:
        with read(OUT / "forms") as mask:
            predict(book, memoryview(mask), args.split, args.limit)
