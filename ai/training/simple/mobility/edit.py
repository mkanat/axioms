"""Inspect ordinary-to-Simple wording proposals for one supplied English passage."""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.simple.mobility.admit import edit, written
from ai.training.simple.mobility.corroborate import spelling
from ai.training.simple.mobility.direct import eligible, flanks
from ai.training.simple.mobility.local import Editor, count, history
from ai.training.simple.mobility.positions import claims, compile_reader, entries, issue
from ai.training.simple.mobility.touching import majority
from ai.training.simple.mobility.train import OUT

if TYPE_CHECKING:
    from ai.training.simple.mobility.admit import Edit
    from ai.training.simple.mobility.positions import Entry
    from ai.training.simple.mobility.train import Row


def active(row: Row, dictionary: list[Entry], base: Path, work: Path) -> list[Edit]:
    """Load only the proposed exchanges that can apply to this query."""
    indexes = [i for i, e in enumerate(dictionary) if eligible(row, e) is not None]
    if not indexes:
        return []
    selected = work / "exchanges.tsv"
    with selected.open("w", encoding="utf-8") as f:
        for k in indexes:
            e = dictionary[k]
            print(*spelling(e), e.round, e.support, sep="\t", file=f)
    question = work / "ordinary.txt"
    question.write_text(" ".join(row) + "\n", encoding="utf-8")
    answers = work / "claims"
    issue(compile_reader(work), base, selected, (question, answers))
    options = []
    for c in claims(answers):
        p = edit(c, c.counts["joint"])._replace(k=indexes[c.k])
        if majority(p):
            options.append(p)
    return options


def describe(rows: Row, writer: Editor, p: Edit) -> None:
    """Explain a proposal without certifying that its new claim is justified."""
    e = writer.dictionary[p.k]
    x, y = spelling(e)
    exact, known = count(flanks(rows, p.i, e), p, writer.seen[p.k])
    print(f"Position {p.i + 1}, {x!r} → {y!r}, discovered in round {e.round}")
    print(
        f"  Of {p.total} closest ordinary uses, {p.x} kept only X and {p.y} used only Y."
    )
    print(
        f"  {known} are discovery witnesses. {exact} placed Y between unchanged immediate neighbors."
    )
    if any(t.k == p.k for t in writer.available):
        print("  This change also passes the literal placement screen.")


def inspect(text: str, *, show_all: bool) -> None:
    """Reuse the published training tables with no second account for the query."""
    row = tuple(tokenize(text).casefold().split())
    dictionary = entries(OUT / "exchanges.tsv")
    with TemporaryDirectory(dir=OUT) as tmp:
        options = active(row, dictionary, OUT, Path(tmp))
    print("Original", " ".join(row), sep="\n")
    if not options:
        print("No proposed exchange reached a majority with two supporting uses.")
        return
    writer = Editor(
        dictionary,
        set(entries(OUT / "strong" / "final-strict.tsv")),
        history(dictionary),
    )
    chosen = dict(writer.select(row, options))
    names = ("joint", "local", "local-reciprocal")
    print("\nThese experimental edits may change facts or meaning.")
    for name in names:
        if name in chosen:
            print(name, " ".join(written(row, [chosen[name]], dictionary)), sep="\n")
        else:
            print(name, "declines to change the passage")
    ids = {chosen[name].k for name in names if name in chosen}
    print("\nTraining evidence")
    for p in sorted(options, key=lambda t: t.rank(dictionary), reverse=True):
        if show_all or p.k in ids:
            describe(row, writer, p)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("passage", help="a quoted sentence or full paragraph")
    parser.add_argument(
        "--all", action="store_true", help="explain every majority proposal"
    )
    args = parser.parse_args()
    inspect(args.passage, show_all=args.all)
