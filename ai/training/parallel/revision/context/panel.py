"""Check individual reports with the clue shown or hidden."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT, Index
from ai.training.parallel.align import tokenize
from ai.training.parallel.revision.context.probe import (
    interpret,
    report,
    resolve,
    score,
)
from ai.training.parallel.revision.context.reader import AUTHORS, GRADES, HERE, panel

if TYPE_CHECKING:
    from ai.training.parallel.revision.context.probe import Case
    from ai.training.parallel.revision.contrast.run import Scores


def audit(q: Case, index: Index) -> set[str]:
    """Identify visible overlaps and count where either candidate is unknown."""
    issues = set()
    first = tuple(w.casefold() for w in tokenize(q.one))
    second = tuple(w.casefold() for w in tokenize(q.two))
    if len(first) != len(second) or [
        (a, b) for a, b in zip(first, second, strict=False) if a != b
    ] != [(q.u, q.v)]:
        issues.add("more than one change")
    known = set(tokenize((q.a + " " + q.b).casefold()))
    if known & {q.noun, q.u, q.v}:
        issues.add("cue or noun in descriptions")
    if not {q.noun, q.u, q.v} <= index.ids.keys():
        issues.add("unknown noun or cue")
    for new in (True, False):
        v = interpret(q.prompt(second=new), index)
        if not all(v.terms):
            issues.add("empty description")
        if set(index.encode(first + second)) & (v.terms[0] | v.terms[1]):
            issues.add("visible description term")
    return issues


def check(q: Case, index: Index, *, trace: bool) -> tuple[Scores, Scores]:
    """Withhold the offset and cue word from the unmarked procedure."""
    a, b = score(q, index, trace=False)
    for second, table in ((False, a), (True, b)):
        raw = q.prompt(second=second).replace("[", "").replace("]", "")
        x, y, result = resolve(raw, index)
        if {x, y} != {q.answer(second=False), q.answer(second=True)}:
            raise ValueError("Missing projection after removing cue marks")
        sign = 1 if x == q.answer(second=second) else -1
        table.update({"plain_" + k: v * sign for k, v in result.items()})
        table["first"] = Fraction(sign)
    if trace:
        print(q.noun, *(f"{k}={float(a[k]):.5g},{float(b[k]):.5g}" for k in a))
    return a, b


def main() -> None:
    """Use immutable data from the new panel, or try one request."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--prompt")
    args = parser.parse_args()
    index = Index(ROOT / "pg19" / "index")
    if args.prompt:
        x, y, result = resolve(args.prompt, index)
        for k, v in result.items():
            print(
                k, *(" ".join(a) for a in ([x] if v > 0 else [y] if v < 0 else [x, y]))
            )
        return
    data = panel()
    table = {}
    issues = {}
    for name, q in data.items():
        issues[name] = audit(q, index)
        table[name] = check(q, index, trace=args.trace)
    nouns = {q.noun for q in data.values()}
    print(
        len(nouns),
        "distinct nouns, earlier",
        sorted(nouns & set((HERE / "earlier.txt").read_text().split())),
    )
    print(
        "before",
        sum(
            tokenize(q.one.casefold()).index(q.u)
            < tokenize(q.one.casefold()).index(q.noun)
            for q in data.values()
        ),
    )
    print("issues", Counter(t for trouble in issues.values() for t in trouble))
    report(list(table.values()))
    main_rules = (
        "unique_near",
        "unique_side",
        "direct_near",
        "back",
        "plain_unique_near",
    )
    for author in AUTHORS:
        rows = [pair for k, pair in table.items() if k[:-1] == author]
        print(
            author, *(sum(a[n] > 0 and b[n] > 0 for a, b in rows) for n in main_rules)
        )
    if GRADES.exists():
        grades = dict(line.split() for line in GRADES.read_text().splitlines())
        print("Agreed")
        report([q for k, q in table.items() if grades[k] == "FF"])
    print("Without overlaps or unknowns")
    clean = [q for k, q in table.items() if not issues[k]]
    if clean:
        report(clean)


if __name__ == "__main__":
    main()
