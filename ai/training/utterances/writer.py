"""Choose a source by signed counts, project an ending and compare its positions."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import END, Index
from ai.training.completion.run import complete
from ai.training.corpus.encyclopedia import tokenize
from ai.training.utterances.changes import load
from ai.training.utterances.measure import absent, predictions, score, sources, summary
from ai.training.utterances.observe import DATA, MARKS, MAX_WORDS, OUT
from ai.training.utterances.origins import Columns, Query, choose, tests
from ai.training.utterances.run import Changes, Openings, Source, spell
from ai.training.utterances.study import Trial
from ai.training.utterances.walking import Step, decisions

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.utterances.measure import Row
    from ai.training.utterances.observe import Words


def columns(book: Index, origins: set[int]) -> Columns:
    """Count the same signed offsets while visiting just rows with these origins."""
    counts = Columns(origins)
    seen: set[Words] = set()
    for y in origins:
        for position in book.witnesses([y], 1):
            n = book.row(position)
            first, stop = book.starts[n : n + 2]
            if (
                not 4 <= stop - first - 2 <= MAX_WORDS
                or book.words[book.text[stop - 2]] not in MARKS
            ):
                continue
            terms = tuple(book.text[first : stop - 1])
            if terms not in seen and all(
                book.words[w][0].isalnum() for w in terms[:-1]
            ):
                counts.observe(terms)
                seen.add(terms)
    return counts


def select(book: Index, changes: Changes, words: Words) -> Source | None:
    """Use the same strongest opening, then signed counts for every tied row."""
    if not 3 <= len(words) < MAX_WORDS or min(words) < 1:
        return None
    corpus = Openings(book, [words], len(words))
    selection = changes.select(corpus.rows(words))
    if selection is None:
        return None
    if selection.tied == 1:
        return selection.chosen
    candidates = [
        s
        for s in corpus.rows(words)
        if changes.strength[(s.old, s.new)] == selection.support
    ]
    matrix = columns(book, {s.new for s in candidates})
    q = Query(
        0,
        words,
        selection.support,
        selection.tied,
        changes.changed_tail(selection.chosen),
    )
    winner = choose(q, changes, matrix, candidates)["position"][0]
    return next(s for s in candidates if s.row == winner)


def endings(book: Index, changes: Changes, source: Source, words: Words) -> Row:
    """Name the three responses from one row so the writer can compare them."""
    result = changes.continuations(source, len(words))
    return {
        "row": str(source.row),
        "at": str(source.at),
        "prompt": spell(book, words),
        **{name: spell(book, result[name]) for name in ("copy", "oneway", "walk")},
    }


def resolve(rows: list[Row]) -> None:
    """Compare signed evidence only where moving the origin changed the text."""
    disputes = []
    for i, row in enumerate(rows):
        row["choice"] = "oneway" if row["row"] else "nearest"
        if row["oneway"] != row["walk"]:
            disputes.append(Step(Trial(i, 0, "", row["prompt"], ""), row))
    if disputes:
        for item, answers in zip(disputes, decisions(disputes), strict=True):
            item.row["choice"] = answers["three all"]
    for row in rows:
        row["checked"] = row[row["choice"]] if row["row"] else ""
        row["fallback"] = row[row["choice"]]


def interactive(prompts: list[str]) -> None:
    """Run without scoring files or references, printing the original row and ID."""
    book = Index(DATA / "index")
    changes = Changes(load("after"), {}, {})
    rows = []
    for prompt in prompts:
        terms = tokenize(prompt).split()
        prefix = tuple(book.encode(terms))
        source = select(book, changes, prefix)
        if source:
            rows.append(endings(book, changes, source, prefix))
        else:
            result = complete(book, terms, "nearest", 16) if terms else ()
            tail = spell(book, tuple(s.word for s in result if s.word != END))
            rows.append(
                {"prompt": prompt, "row": "", "nearest": tail, "oneway": "", "walk": ""}
            )
    resolve(rows)
    names = sources(DATA, {int(r["row"]) for r in rows if r["row"]})
    for original, r in zip(prompts, rows, strict=True):
        if r["row"]:
            n = int(r["row"])
            start, end = book.starts[n : n + 2]
            line = spell(book, tuple(book.text[start : end - 1]))
            print("Tatoeba", names[n].uid, names[n].owner, line)
        print(r["choice"], original, "→", r["fallback"] or "[no evidence]")


def saved(split: str) -> Iterator[tuple[str, str]]:
    """Read only prompts and previously computed Nearest completions."""
    if split == "books":
        with (OUT / "prose-4.tsv").open(encoding="utf-8") as stream:
            for line in stream:
                values = line.rstrip("\n").split("\t")
                yield values[2], values[-2]
    else:
        for r in predictions(OUT / "test-4-earlier.tsv"):
            yield r["prompt"], r["nearest"]


def reconstruct(book: Index, changes: Changes, split: str) -> list[Row]:
    """Replay all source decisions, checking tied and untied rows."""
    tied = {int(r["uid"]): r for r in predictions(OUT / f"{split}-positions.tsv")}
    rows = []
    for r, (prompt, nearest) in zip(
        predictions(OUT / f"{split}-4.tsv"), saved(split), strict=True
    ):
        if prompt != r["prompt"]:
            raise ValueError("Different prompts")
        uid = int(r["uid"])
        row = {
            "uid": str(uid),
            "prompt": prompt,
            "nearest": nearest,
            "row": "",
            "copy": "",
            "oneway": "",
            "walk": "",
        }
        if r["row"]:
            winner = tied.get(uid, {})
            n = int(winner.get("position_row", r["row"]))
            start, stop = book.starts[n : n + 2]
            p = tuple(book.encode(prompt.split()))
            (pos,) = (i for i, y in enumerate(p) if y != book.text[start + i])
            chosen = Source(
                n,
                pos,
                book.text[start + pos],
                p[pos],
                tuple(book.text[start + len(p) : stop - 1]),
            )
            row.update(endings(book, changes, chosen, p))
            if row["oneway"] != winner.get("position", r["oneway"]) or row[
                "copy"
            ] != winner.get("position copy", r["copy"]):
                raise ValueError("Different continuation")
        rows.append(row)
    resolve(rows)
    return rows


def evaluate(split: str) -> None:
    """Tabulate the combined rule, the fallback and lexical reuse."""
    responses = reconstruct(
        Index(DATA / "index"), Changes(load("after"), {}, {}), split
    )
    norm = Index(OUT / "normalized")
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    subsets: dict[str, Counter[str]] = defaultdict(Counter)
    choices = Counter()
    for q, r in zip(tests(split), responses, strict=True):
        if q.uid != int(r["uid"]) or q.prompt != r["prompt"]:
            raise ValueError("Out of order")
        choices[r["choice"]] += 1
        groups = {
            "new ending": absent(norm, q.target),
            "new complete": absent(norm, q.prompt + " " + q.target),
        }
        for rule in ("copy", "oneway", "walk", "checked", "fallback", "nearest"):
            score(q, r, rule, counts[rule])
            for name, yes in groups.items():
                if yes:
                    score(q, r, rule, subsets[name + " " + rule])
    print("Choices", dict(choices))
    summary(counts)
    summary(subsets)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", choices=["test", "books"])
    parser.add_argument("prompts", nargs="*")
    args = parser.parse_args()
    if args.score:
        evaluate(args.score)
    elif args.prompts:
        interactive(args.prompts)
    else:
        parser.print_help()
