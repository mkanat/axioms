"""Test whether observed signed positions can reject an unsupported change."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.prepare import number
from ai.training.utterances import judgments, readings
from ai.training.utterances.matched import BOOKS, UTTERANCES, WORK
from ai.training.utterances.measure import cases
from ai.training.utterances.observe import DATA, MARKS, MAX_WORDS, OUT
from ai.training.utterances.study import panel

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.utterances.observe import Words

START = -2
END = 0
WIDTH = 4
RANGE = MAX_WORDS + 2


def bit(distance: int) -> int:
    """Address one signed distance through the largest possible End."""
    return 1 << (RANGE + distance)


class Proposal(NamedTuple):
    """Keep the same source and compare its two endings with the prompt in place."""

    original: Words
    changed: Words
    origin: int
    positions: Words
    width: int = WIDTH

    @classmethod
    def create(
        cls, book: Index, prompt: str, copy: str, changed: str, origin: int
    ) -> Proposal:
        """Include Start, the terminal Mass and End as separate positions."""
        prefix = [START, *book.encode(prompt.split())]
        first = (*prefix, *book.encode(copy.split()), END)
        second = (*prefix, *book.encode(changed.split()), END)
        altered = tuple(
            i for i, (a, b) in enumerate(zip(first, second, strict=True)) if a != b
        )
        if -1 in first or -1 in second or not altered:
            raise ValueError("Missing Mass or unchanged ending")
        return cls(first, second, origin + 1, altered, len(prefix) - 1)


class Matrix:
    """Record M(A,B) for the ordered Masses needed by the proposals."""

    def __init__(self, questions: Iterable[Proposal]) -> None:
        """Allocate requested cells without using any reference answer."""
        self.rows: dict[int, dict[int, int]] = {}
        for q in questions:
            for terms in (q.original, q.changed):
                for i in q.positions:
                    row = self.rows.setdefault(terms[i], {})
                    for anchor in terms:
                        row.setdefault(anchor, 0)

    def observe(self, terms: Words) -> None:
        """Count a distance once regardless of how many occurrences support it."""
        for i, word in enumerate(terms):
            row = self.rows.get(word)
            if row:
                for j, anchor in enumerate(terms):
                    if i != j and anchor in row:
                        row[anchor] |= bit(i - j)

    def train(self, book: Index) -> None:
        """Scan the same simple 4-12-word training units as before."""
        letters = [bool(w) and w[0].isalnum() for w in book.words]
        marks = {book.ids[m] for m in MARKS if m in book.ids}
        for n, start in enumerate(book.starts[:-1]):
            stop = book.starts[n + 1] - 2
            if not 4 <= stop - start <= MAX_WORDS or book.text[stop] not in marks:
                continue
            terms = tuple(book.text[start:stop])
            if all(letters[w] for w in terms):
                self.observe((START, *terms, book.text[stop], END))

    def missing(self, terms: Words, proposal: Proposal) -> Counter[str]:
        """Count unsupported signed relations and compare looser requirements."""
        misses: Counter[str] = Counter()
        for i in proposal.positions:
            for j, anchor in enumerate(terms):
                if i == j or (j in proposal.positions and j < i):
                    continue
                mask = self.rows[terms[i]][anchor]
                d = i - j
                if mask & bit(d):
                    continue
                misses["all"] += 1
                misses["unsigned"] += not mask & bit(-d)
                misses["together"] += not mask
                misses["one away"] += abs(d) == 1
                misses["two away"] += abs(d) <= 2
                misses["origin"] += j == proposal.origin
                misses["opening"] += 1 <= j <= proposal.width
                misses["earlier"] += j < i or j in proposal.positions
                misses["later"] += j > i
                misses["boundaries"] += j in {0, len(terms) - 2, len(terms) - 1}
        return misses

    def allow(self, q: Proposal) -> dict[str, bool]:
        """Keep the projected ending or revert to the unmodified source as a whole."""
        before = self.missing(q.original, q)
        after = self.missing(q.changed, q)
        tests = {"forward": True}
        for name in (
            "all",
            "unsigned",
            "together",
            "one away",
            "two away",
            "origin",
            "opening",
            "earlier",
            "later",
            "boundaries",
        ):
            tests[name] = after[name] == 0
            tests["no worse " + name] = after[name] <= before[name]
        return tests


def trace(book: Index, evidence: Matrix, task: Proposal) -> None:
    """Show each missing signed position and where that pair was observed."""
    words = {START: "Start", END: "End"}
    for i in task.positions:
        w = task.changed[i]
        for j, a in enumerate(task.changed):
            if i == j:
                continue
            mask = evidence.rows[w][a]
            if mask & bit(i - j) == 0:
                seen = [d for d in range(-RANGE, RANGE + 1) if mask & bit(d)]
                print(
                    book.words[w],
                    "at",
                    i - j,
                    "from",
                    words[a] if a in words else book.words[a],
                    "observed",
                    seen,
                )


def evaluate(split: str, show: list[int]) -> None:
    """Use the same fixed sources as the original four-word run."""
    book = Index(DATA / "index")
    tasks = {}
    targets = {}
    copies = 0
    for q, r in cases(OUT, panel(split, WIDTH), split + "-4", earlier=False):
        copies += r["copy"] == q.target
        if r["copy"] != r["oneway"]:
            tasks[q.uid] = Proposal.create(
                book, q.prompt, r["copy"], r["oneway"], int(r["at"])
            )
            targets[q.uid] = r["copy"] == q.target, r["oneway"] == q.target
    evidence = Matrix(tasks.values())
    evidence.train(book)
    for uid in show:
        print("Tatoeba", uid)
        trace(book, evidence, tasks[uid])
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    for uid, task in tasks.items():
        result = evidence.allow(task)
        copied, changed = targets[uid]
        for key, accept in result.items():
            c = totals[key]
            c["changed"] += accept
            c["gain"] += accept and changed
            c["loss"] += accept and copied
    print(split, "copied", copies)
    for label, c in totals.items():
        print(label, dict(c), copies + c["gain"] - c["loss"])


type Alternatives = dict[str, tuple[str, str, int]]


def examples(group: str) -> tuple[Index, Alternatives]:
    """Reconstruct the alternatives from the two completed blind studies."""
    if group == "novel":
        book = Index(DATA / "index")
        wanted = {item.source for item in readings.displays() if item.group == group}
        return book, {
            q.prompt: (r["copy"], r["oneway"], int(r["at"]))
            for q, r in cases(OUT, panel("test", WIDTH), "test-4", earlier=False)
            if q.uid in wanted
        }
    donor = judgments.GROUPS[group]
    matches = {item.source for item in judgments.study() if item.group == group}
    book = Index((BOOKS if donor == "pg19" else UTTERANCES) / "index")
    choices: Alternatives = {}
    with (WORK / "pg19-test.tsv").open(encoding="utf-8") as rows:
        for line in rows:
            _, _, prompt, _, name, n, copy, projected, _ = line.rstrip("\n").split("\t")
            if name == donor and number(prompt) in matches:
                start = book.starts[int(n)]
                (at,) = (
                    i
                    for i, w in enumerate(prompt.split())
                    if book.words[book.text[start + i]] != w
                )
                choices[prompt] = copy, projected, at
    return book, choices


def blind(group: str) -> None:
    """Reuse exactly the two displays already rated for each selected prompt."""
    reference = readings.KEY if group == "novel" else judgments.KEY
    book, choices = examples(group)
    if len(choices) != readings.SIZE:
        raise ValueError("Incomplete display set")
    tasks = {p: Proposal.create(book, p, *variants) for p, variants in choices.items()}
    evidence = Matrix(tasks.values())
    evidence.train(book)
    judgments_by_id = {}
    for row in reference.read_text(encoding="utf-8").splitlines():
        code, a, b = row.split()
        judgments_by_id[code] = min(int(a), int(b))
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    for prompt, task in tasks.items():
        copy, projected, _ = choices[prompt]
        scores = [
            judgments_by_id[sha256((prompt + " " + t).encode()).hexdigest()[:14]]
            for t in (copy, projected)
        ]
        for name, accept in {"copy": False, **evidence.allow(task)}.items():
            c = totals[name]
            c["accepted"] += accept
            c["natural"] += scores[int(accept)] == 2
            c["possible"] += scores[int(accept)] >= 1
    for label, c in totals.items():
        print(group, label, dict(c))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test", "blind"))
    parser.add_argument("--show", type=int, nargs="*", default=[])
    args = parser.parse_args()
    if args.split == "blind":
        for group_name in ("novel", "changed-tatoeba", "changed-pg19"):
            blind(group_name)
    else:
        evaluate(args.split, args.show)
