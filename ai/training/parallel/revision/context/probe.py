"""Change one other word in the prompt and ask for a different report."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT, Index
from ai.training.interiors.run import sample
from ai.training.parallel.align import tokenize
from ai.training.parallel.revision.blocks import examples, project
from ai.training.parallel.revision.contrast.reading import digest

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.revision.contrast.run import Scores

PILOT = Path(__file__).parents[3] / "ambiguous"
MODES = ("exact", "absolute", "side", "near")
LIMIT = 40


class Case(NamedTuple):
    """One independent pair with two uses of the same Mass."""

    noun: str
    u: str
    v: str
    a: str
    b: str
    one: str
    two: str

    def prompt(self, *, second: bool) -> str:
        """Use two earlier filing examples and mark just one context word."""
        prefix = [
            f"The tag is Valo. | {self.noun} | The clerk files Valo under {self.a}.",
            f"The tag is Kera. | {self.noun} | The clerk files Kera under {self.b}.",
        ]
        if digest("show" + self.noun)[0] < "8":
            prefix.reverse()
        words = list(tokenize(self.two if second else self.one))
        mark = [w.casefold() for w in words].index(self.v if second else self.u)
        words[mark] = "[" + words[mark] + "]"
        suffix = f"The tag is Zoro. | {self.noun} | {' '.join(words)} | The clerk files"
        return " | ".join([*prefix, suffix])

    def answer(self, *, second: bool) -> Row:
        """Keep the intended report outside inference."""
        return tokenize(f"Zoro under {self.b if second else self.a}.")


def read(path: Path) -> list[Case]:
    """Use the earlier ambiguous prompts in their supplied format."""
    return [
        Case(*line.split("\t"))
        for line in path.read_text(encoding="utf-8").splitlines()
    ]


def pilot() -> list[Case]:
    """Use the 78 existing same-noun contrasts for exploration."""
    return [
        q
        for prefix in ("", "new-")
        for suffix in ("af", "gp", "qz")
        for q in read(PILOT / f"{prefix}{suffix}.tsv")
    ]


def windows(index: Index, word: int) -> Iterator[dict[int, int]]:
    """Keep up to forty Masses on either side without crossing paragraphs."""
    t = index.text
    for p in sample(index.witnesses([word], 1), 120_000):
        row: dict[int, int] = {}
        for sign in (-1, 1):
            for r in range(1, LIMIT + 1):
                d = sign * r
                if not t[p + d]:
                    break
                row[d] = t[p + d]
        yield row


def signs(d: int, j: int) -> tuple[str, ...]:
    """Return nested sets of placements, from exact through either side."""
    if d == j:
        return MODES
    if d == -j:
        return "absolute", "near"
    return MODES[2:] if d * j > 0 else MODES[3:]


def difference(
    origin: int,
    clues: set[tuple[int, int]],
    ab: tuple[set[int], set[int]],
    index: Index,
) -> Scores:
    """At one spelling, tally the ways its nearby words distinguish the readings."""
    a, b = ab
    denom: Counter[tuple[str, int]] = Counter()
    hits: Counter[tuple[str, int, str]] = Counter()
    for row in windows(index, origin):
        seen = set(row.values())
        left, right = not a.isdisjoint(seen), not b.isdisjoint(seen)
        if not left and not right:
            continue
        modes = {
            s
            for d, cue in clues
            if cue in seen
            for j, w in row.items()
            if w == cue
            for s in signs(d, j)
        }
        for owner, present in enumerate((left, right)):
            if present:
                for rule in ("unique", "both") if left != right else ("both",):
                    denom[(rule, owner)] += 1
                    for mode in modes:
                        hits[(rule, owner, mode)] += 1
    result = {}
    for name in ("unique", "both"):
        for mode in MODES:
            p, q = (
                Fraction(hits[(name, i, mode)], max(1, denom[(name, i)]))
                for i in (0, 1)
            )
            result[f"{name}_{mode}"] = p - q
    return result


def direct(index: Index, cue: int, d: int, ab: tuple[set[int], set[int]]) -> Scores:
    """Use each candidate's Masses in place of the word under consideration."""
    selected = ab[0] | ab[1]
    counts: Counter[tuple[str, int]] = Counter()
    for row in windows(index, cue):
        counts.update(
            {
                (mode, w)
                for j, w in row.items()
                if w in selected
                for mode in signs(-d, j)
            }
        )
    size = index.frequency(cue)
    result = {}
    for mode in MODES:
        first, second = (
            max(
                (
                    Fraction(counts[(mode, w)], index.frequency(w) + size)
                    for w in candidates
                ),
                default=Fraction(),
            )
            for candidates in ab
        )
        result["direct_" + mode] = first - second
    return result


class Reading(NamedTuple):
    """Two reports, a shared origin and the exposed cue."""

    left: Row
    right: Row
    noun: int
    cue: int
    offset: int
    terms: tuple[set[int], set[int]]


def interpret(text: str, index: Index) -> Reading:
    """Recover the central word, surrounding cue and differing descriptive words."""
    x, y = examples(text)
    (noun,) = x.past[-1]
    row = tuple(w.casefold() for w in x.current[-1] if w != "]")
    (noun_id,) = index.encode((noun,))
    if "[" in row:
        k = row.index("[")
        (cue_id,) = index.encode((row[k + 1],))
        d = k - (row.index(noun) - int(row.index(noun) > k))
    else:
        d, cue_id = 0, -1

    def terms(report: Row, other: Row) -> set[int]:
        differ = set(report).difference(other, x.past[0], y.past[0])
        return {
            j
            for j in index.encode(tuple(differ))
            if 0 < index.frequency(j) <= 1_500_000 and index.words[j].isalpha()
        }

    a = terms(x.ending, y.ending)
    b = terms(y.ending, x.ending)
    return Reading(
        project(x, separate=False),
        project(y, separate=False),
        noun_id,
        cue_id,
        d,
        (a, b),
    )


def resolve(text: str, index: Index) -> tuple[Row, Row, Scores]:
    """Use only visible information to choose complete endings."""
    q = interpret(text, index)
    if q.offset:
        scores = difference(q.noun, {(q.offset, q.cue)}, q.terms, index)
        scores.update(direct(index, q.cue, q.offset, q.terms))
        scores["back"] = scores["unique_near"] or scores["direct_near"]
    else:
        ex = examples(text)[0]
        (noun,) = ex.past[-1]
        row = tuple(w.casefold() for w in ex.current[-1])
        center = row.index(noun)
        clues = {
            (i - center, w)
            for i, w in enumerate(index.encode(row))
            if i != center
            and 0 < index.frequency(w) <= 1_500_000
            and index.words[w].isalpha()
        }
        scores = difference(q.noun, clues, q.terms, index)
    return q.left, q.right, scores


def score(q: Case, index: Index, *, trace: bool) -> tuple[Scores, Scores]:
    """Compare each independent output with its reader-specified report."""
    values = []
    for second in (False, True):
        first, last, margins = resolve(q.prompt(second=second), index)
        if {first, last} != {q.answer(second=False), q.answer(second=True)}:
            raise ValueError(q.noun, first, last)
        values.append(
            margins
            if first == q.answer(second=second)
            else {k: -v for k, v in margins.items()}
        )
    a, b = values
    if trace:
        print(q.noun, *(f"{k}={float(a[k]):.5g},{float(b[k]):.5g}" for k in a))
    return a, b


def report(rows: list[tuple[Scores, Scores]]) -> None:
    """Count same answers, ties and changed reports separately."""
    print(len(rows), "pairs")
    print("rule credit paired opposite same any_ties")
    for key in rows[0][0]:
        vals = [(a[key], b[key]) for a, b in rows]
        print(
            key,
            sum((0.5 if not x else int(x > 0)) for p in vals for x in p),
            sum(x > 0 and y > 0 for x, y in vals),
            sum(x < 0 and y < 0 for x, y in vals),
            sum(x * y < 0 for x, y in vals),
            sum(x * y == 0 for x, y in vals),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    source = Index(ROOT / "pg19" / "index")
    report([score(case, source, trace=args.trace) for case in pilot()])
