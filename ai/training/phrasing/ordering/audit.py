"""Audit co-mentions after the prediction files and answer key have been fixed."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT, Index
from ai.training.corpus.encyclopedia import tokenize
from ai.training.definitions.run import Corpus
from ai.training.phrasing.ordering.positions import origin, placements, witnesses
from ai.training.phrasing.ordering.run import HERE, OUT
from ai.training.phrasing.ordering.score import read_trials
from ai.training.phrasing.ordering.search import span
from ai.training.phrasing.score import saved
from ai.training.subjects.case import read
from ai.training.subjects.study import contains

if TYPE_CHECKING:
    from ai.training.phrasing.ordering.positions import Pair
    from ai.training.phrasing.score import Row


def rows(table: Index, label: str) -> set[int]:
    """Locate a full Collection, including headings long enough to have initials."""
    ids = table.encode(label.split())
    result = set()
    for p in table.witnesses(ids, min(3, len(ids))):
        start = p + 1 - len(ids)
        if start >= 0 and list(table.text[start : p + 1]) == ids:
            result.add(table.row(p))
    return result


def present(table: Index, trace: Row) -> bool:
    """Test for the answer anywhere in the selected subject's full introduction."""
    if not trace["row"]:
        return False
    row = int(trace["row"])
    a, b = table.starts[row : row + 2]
    return contains(table.text[a : b - 1], table.encode(trace["ordered"].split()))


def report() -> None:
    """Distinguish novel combinations from previously witnessed pairs."""
    t = Index(ROOT / "structured" / "index")
    data = read_trials(OUT / "structured-test.tsv", "test")
    trace = saved(HERE / "trace.tsv")
    subjects = {x.question.subject for x in data}
    answers = {x.question.expected for x in data}
    requests = {(x.question.subject, x.question.expected) for x in data}
    print("subjects also used as answers", len(subjects & answers))
    print("requests", len(requests), "unordered", len({frozenset(x) for x in requests}))
    labels = subjects | answers
    uses = {label: rows(t, label) for label in sorted(labels)}
    seen = Counter()
    for trial, record in zip(data, trace, strict=True):
        q = trial.question
        if record["ordered"] != trial.first("ordered") or record["i"] != trial.row["i"]:
            raise ValueError("Inconsistent trace")
        together = bool(uses[q.subject] & uses[q.expected])
        seen["eligible prompts"] += 1
        seen["references never together"] += not together
        if trial.hit("ordered"):
            seen["hits"] += 1
            seen["hits never together"] += not together
            seen["hits in chosen introduction"] += present(t, record)
            seen["hits with a decimal string"] += record["word"].isdecimal()
            seen["hits with exact adjacencies"] += (
                record["offset"] == record["gap"] == "1"
            )
    print(dict(seen))


def alternatives(source: str) -> None:
    """Display the leading changes of neighbor before removing the subject rows."""
    book = Corpus(ROOT / source)
    t = book.table
    case = read(ROOT / source, len(t.words))
    done = set()
    for record in saved(OUT / f"{source}-test.tsv"):
        raw = tokenize(record["prompt"]).split()
        at = origin(t, t.encode(raw), *span(raw, record["subject"]))
        if not at or at in done:
            continue
        done.add(at)
        pairs = set(witnesses(book, case, at))
        seen: dict[Pair, set[int]] = defaultdict(set)
        for a, b in pairs:
            x, y = placements(t, a), placements(t, b)
            for w in x.keys() & y.keys():
                if x[w] and y[w] and x[w] != y[w]:
                    seen[(x[w], y[w])].add(w)
        counts = Counter(
            {
                (u, v): len(values) - len(seen.get((v, u), ()))
                for (u, v), values in sorted(seen.items())
            }
        )
        print(t.words[at.code], len(pairs), "pairs")
        for (u, v), margin in counts.most_common(4):
            print(
                t.words[u],
                t.words[v],
                len(seen[(u, v)]),
                len(seen.get((v, u), ())),
                "margin",
                margin,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--alternatives", choices=["structured", "encyclopedia"])
    args = parser.parse_args()
    if args.alternatives:
        alternatives(args.alternatives)
    else:
        report()
